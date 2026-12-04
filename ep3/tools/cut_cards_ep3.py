"""Cut the Ep 3 Flow sprite sheets (3, sometimes 4, figures per 1376x768 image on #00FF00) into card cells for
render/cards_hook.py. A copy of ep2/tools/cut_cards_ep2.py (left untouched) with four changes for the Ep 3 sheets:

  1. strip_lines: Flow copied the layout template into most officer18 sheets (thin grey box outlines round each figure
     and a dark ground line under the feet). Straight horizontal / vertical runs that are thin (open green a few px
     either side) and unsaturated (grey, not the brown bell rope) are keyed out before the figures are found. Under a
     shoe the line is not thin, so the soles are kept.
  2. Every sheet's code is free text (W1k / W2i keys + in-betweens, E1k, G1 ...) and the spec names the cells in
     cycle order; '_walks' can give a walk list explicitly (cycle order), '_mirror' makes a cell by mirroring another
     (the front/back walks Flow drew with the same leg forward in every contact frame).
  3. Height normalisation: every cell is rescaled so the standing figure is HEIGHT px tall across the whole set (Flow
     draws each sheet, and sometimes each figure, at its own scale). Standing sheets (turnaround, walks) are scaled by
     their own figures (per sheet median; a figure more than OUTLIER off the median is treated as a Flow slip and
     scaled on its own); pose sheets are scaled by the figures '_ref' names as standing (code -> indices), else by the
     set's median sheet scale (seated, reaching and rope poses can't be measured).
  4. Facing v2 data as in Ep 2 (turn table, faces, 'facing': 2).
  5. Facing v3 (Dec 1; FACINGS_V3.md): standing turnaround sheets T1-T3 at 22.5-degree steps. Their cells are named by
     the bearing they were drawn at (0 = facing the lens, 90 = profile facing image-right, 180 = back):
         T1 -> s000 s022 s045    T2 -> s067 s090 s112    T3 -> s135 s157 s180
     (the spec may write 'T1': None for these defaults, or list names when Flow drew a fourth figure). A set with T
     sheets (or '_facing': 3) gets set.json 'facing': 3, 'bearings' (the drawn ones), 'stand_cells' {bearing: cell},
     stand 's000', and a 16-direction signed 'turn' table [a, cell, flip] (a = -b plain, +b mirrored; a cell the spec's
     '_faces' records as drawn 'left' swaps them). Poses: the spec's '_bearings' {cell: bearing} gives each pose
     group (pa, pb ...) a signed table in set.json 'pose_bearings', so the hook picks the nearest drawn bearing.
     Walk names (ga wa ea ha fa), leg_swap and '_mirror' are unchanged. '_srcdir' reads a set's sheets from another
     folder (the synthetic c_v3test), .jpg or .png.

  python ep3/tools/cut_cards_ep3.py scan [id ...]   -> numbered contact sheets per character in ep3/cards_scan/
  python ep3/tools/cut_cards_ep3.py cut [id ...]    -> cells into tests/lookdev/assets/sprites/c_<id>/ + cells.json + set.json
                                                      (then leg_swap.py kits: the spec's '_legswap' opposite-leg frames)
  python ep3/tools/cut_cards_ep3.py patch [id ...]  -> only rewrite set.json's facing data from the spec

Sources: C:/15minhistorystyle/projects/American_Imperialism/ep3/flow/in/sprites/sprite_<id>_<code>.jpg (Flow project
"EP3 · Cold Open"; _superseded/ ignored). cards_spec_ep3.py maps each sheet's figures, left to right, to cell names.
Check the result with ep3/tools/sprite_tester.py (cycle loops, walk-around, coverage sheet).
"""
import json, os, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'lookdev'))
from cut_sets import key, drop_lines  # noqa: E402

SRC = 'C:/15minhistorystyle/projects/American_Imperialism/ep3/flow/in/sprites'
OUT = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SCAN = os.path.join(ROOT, 'ep3', 'cards_scan')
IDS = ['us_c9', 'officer18', 'ph18_man', 'ph18_woman']
HEIGHT = None           # px, the standing figure in every cell after normalising (None: the set's own turnaround
                        # median, so the cells are scaled as little as possible)
OUTLIER = 0.04          # a standing figure this far off its sheet's median height is rescaled on its own
# facing v3: standing turnaround sheets and the cells they make, named by drawn bearing
V3_SHEETS = {'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180']}
V3_BEARING = {c: b for b, c in zip((0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180), sum(V3_SHEETS.values(), []))}
V3_SLOTS = (0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180)
HEAD_MIN = 6.8          # a set whose front stand cell measures under this many heads gets the head-scale fix ...
HEAD_TARGET = 7.2       # ... by the factor that brings it to this (head_fix.k_for)


def bearing_of(c, sp=None):
    """(Dec 1, real bearings) a stand cell's DRAWN bearing: the spec's '_drawn' {cell: deg}, else the nominal v3 name
    (s022 = 22.5), else the number in an 'sNNN' name (s040 = 40: Flow rarely draws a true 22.5, so cells are named by
    the bearing the scene logs measured). None for any other cell."""
    if sp and c in sp.get('_drawn', {}):
        return float(sp['_drawn'][c])
    if c in V3_BEARING:
        return V3_BEARING[c]
    if len(c) == 4 and c[0] == 's' and c[1:].isdigit():
        return float(int(c[1:]))
    return None


def _is_stand_sheet(code):
    """turnaround sheets: A1/A2 (v2) and T1-T3 (v3, with retake suffixes: T1b, T2alt, v1A2 ...)"""
    c = code[2:] if code.startswith('v1') else code
    return c[:1] == 'A' or c in V3_SHEETS or (c[:1] == 'T' and c[1:2].isdigit())


def _names(code, names):
    return V3_SHEETS[code] if names is None and code in V3_SHEETS else names


def strip_lines(rgb, alpha, min_run=60, thin=3, sat_max=0.22):
    """key out the template's box outlines and ground lines: straight horizontal or vertical runs, at least min_run px
    long, thin (open green `thin` px above and below / left and right) and grey. Returns the new alpha."""
    m = alpha > 0.15
    mx, mn = rgb.max(-1), rgb.min(-1)
    grey = (mx - mn) < sat_max
    cand = m & grey
    out = alpha.copy()
    kill = np.zeros_like(m)
    for axis in (0, 1):                     # 0: horizontal lines (runs along x), 1: vertical lines
        c = cand if axis == 0 else cand.T
        mm = m if axis == 0 else m.T
        # thin: open green `thin` px above AND below (else it's a sole, a trouser hem, a figure's edge)
        up = np.zeros_like(mm)
        dn = np.zeros_like(mm)
        up[thin:] = mm[:-thin]
        dn[:-thin] = mm[thin:]
        thin_px = c & ~up & ~dn
        line = nd.binary_opening(thin_px, structure=np.ones((1, min_run), bool))   # long straight thin runs
        # cover the line's anti-aliased width (a row either side) and its fading ends, never into solid figure
        line = nd.binary_dilation(line, structure=np.ones((3, 9), bool)) & c & ~(up & dn)
        kill |= line if axis == 0 else line.T
    out[kill] = 0
    # the faint outline is soft: pixels next to a killed line that are themselves barely solid go too
    near = nd.binary_dilation(kill, iterations=2)
    out[near & (alpha < 0.6) & grey] = 0
    return out


def figures(alpha, min_frac=0.08):
    mask = drop_lines(alpha > 0.5)
    lab, n = nd.label(mask)
    if n == 0:
        return lab, []
    sizes = nd.sum(mask, lab, range(1, n + 1))
    objs = nd.find_objects(lab)
    big = [i + 1 for i, s in enumerate(sizes) if s > sizes.max() * min_frac]
    boxes = {i: objs[i - 1] for i in big}
    for i in range(1, n + 1):  # crumbs join the nearest figure
        if i in boxes or sizes[i - 1] < 30:
            continue
        cx = (objs[i - 1][1].start + objs[i - 1][1].stop) / 2
        j = min(boxes, key=lambda k: abs((boxes[k][1].start + boxes[k][1].stop) / 2 - cx))
        lab[lab == i] = j
    merged = []
    for k in sorted(boxes, key=lambda k: boxes[k][1].start):
        s = boxes[k]
        if merged:
            p = merged[-1]
            ov = min(p['x1'], s[1].stop) - max(p['x0'], s[1].start)
            if ov > 0.6 * min(p['x1'] - p['x0'], s[1].stop - s[1].start):
                p['ids'].append(k)
                p['x0'], p['x1'] = min(p['x0'], s[1].start), max(p['x1'], s[1].stop)
                p['y0'], p['y1'] = min(p['y0'], s[0].start), max(p['y1'], s[0].stop)
                continue
        merged.append(dict(ids=[k], x0=s[1].start, x1=s[1].stop, y0=s[0].start, y1=s[0].stop))
    return lab, merged


def split_by_legs(alpha, expect):
    """Figures that touch merge into one blob. Their feet don't: find the leg groups in the bottom band of the
    figures, and cut between them at the emptiest column."""
    mask = drop_lines(alpha > 0.5)
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return None
    y0, y1 = ys.min(), ys.max()
    band = mask[int(y1 - 0.28 * (y1 - y0)):y1 + 1]
    band = nd.binary_closing(band, iterations=3)
    lab, n = nd.label(band)
    if n < expect:
        return None
    sizes = nd.sum(band, lab, range(1, n + 1))
    keep = sorted(range(1, n + 1), key=lambda i: -sizes[i - 1])[:expect]
    centers = sorted(np.mean(np.nonzero(lab == i)[1]) for i in keep)
    occ = mask.sum(0)
    cuts = [0]
    for a, b in zip(centers, centers[1:]):
        a, b = int(a), int(b)
        cuts.append(a + int(np.argmin(occ[a:b])))
    cuts.append(mask.shape[1])
    lab2 = np.zeros(mask.shape, int)
    figs = []
    for k in range(expect):
        sub = np.zeros_like(mask)
        sub[:, cuts[k]:cuts[k + 1]] = mask[:, cuts[k]:cuts[k + 1]]
        if not sub.any():
            continue
        lab2[sub] = k + 1
        yy, xx = np.nonzero(sub)
        figs.append(dict(ids=[k + 1], x0=xx.min(), x1=xx.max() + 1, y0=yy.min(), y1=yy.max() + 1))
    return lab2, figs


def clean_edges(rgb, alpha):
    """No green fringe: clamp spill, pull the alpha in one px, fill transparent pixels with the nearest solid colour
    (see the Ep 2 cutter)."""
    rgb = rgb.copy()
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rgb[..., 1] = np.minimum(g, np.maximum(r, b))
    # (Ep 3) structures only a few px wide - a rope, a spoon - would vanish under the erosion and sit at ~0.6 alpha
    # (half green): keep them, a little firmer. The template lines are gone already (strip_lines).
    some = alpha > 0.35
    thin = some & ~nd.binary_opening(some, iterations=2)
    alpha = np.where(thin, np.clip(alpha * 1.5, 0, 1), nd.grey_erosion(alpha, size=(3, 3)))
    solid = alpha > 0.6
    if solid.any():
        _, (iy, ix) = nd.distance_transform_edt(~solid, return_indices=True)
        rgb = np.where(solid[..., None], rgb, rgb[iy, ix])
    return rgb, alpha


def drop_crumbs(a, frac=0.04, gap=8, edge_px=2):
    """bits of a neighbour left in a figure's box after the split (see the Ep 2 cutter)"""
    lab, n = nd.label(a > 0.5)
    if n < 2:
        return a
    sizes = nd.sum(np.ones_like(a), lab, range(1, n + 1))
    main = int(np.argmax(sizes)) + 1
    near = nd.binary_dilation(lab == main, iterations=gap)
    out = a.copy()
    for i in range(1, n + 1):
        cols = np.nonzero((lab == i).any(0))[0]
        edge = cols.min() < edge_px or cols.max() >= a.shape[1] - edge_px
        if i != main and sizes[i - 1] < frac * sizes.max() and (edge or (sizes[i - 1] < 0.015 * sizes.max() and not (near & (lab == i)).any())):
            out[nd.binary_dilation(lab == i, iterations=2)] = 0
    return out


def drop_labels(alpha, band=80, gap=12, max_px=400):
    """(ph18_woman H1) Flow's corner label ("H1", ~100 px per glyph) survived the key and joined the nearest figure as
    crumbs: small pieces in the top or bottom `band` rows, more than `gap` px from any big piece, are removed"""
    lab, n = nd.label(alpha > 0.5)
    if n < 2:
        return alpha
    sz = nd.sum(alpha > 0.5, lab, range(1, n + 1))
    big = nd.binary_dilation(np.isin(lab, [i + 1 for i in range(n) if sz[i] > 5000]), iterations=gap)
    out = alpha.copy()
    for i, sl in enumerate(nd.find_objects(lab)):
        if sz[i] >= max_px or not (sl[0].stop <= band or sl[0].start >= alpha.shape[0] - band):
            continue
        piece = lab == i + 1
        if not (big & piece).any():
            out[nd.binary_dilation(piece, iterations=2)] = 0
    return out


def cells_of(path, expect=None, splitx=()):
    rgb, alpha = key(path)
    alpha = strip_lines(rgb, alpha)
    rgb, alpha = clean_edges(rgb, alpha)
    alpha = drop_labels(alpha)
    for x in splitx:                                   # figures that touch (band98_B2's tuba bells): a hand-placed cut
        alpha[:, max(0, x - 1):x + 2] = 0
    lab, figs = figures(alpha)
    if expect and len(figs) < expect:
        res = split_by_legs(alpha, expect)
        if res:
            lab, figs = res
    # thin parts the figure finder's opening removed (the officer's bell rope, ~3 px): every piece of the raw mask
    # goes back to the figure it touches, or a free one (a rope let go) to the nearest figure by x
    raw = alpha > 0.5
    rlab, rn = nd.label(raw)
    fmasks = [nd.binary_dilation(np.isin(lab, fg['ids']), iterations=2) for fg in figs]
    extra = [np.zeros_like(raw) for _ in figs]
    if figs and rn:
        robj = nd.find_objects(rlab)
        rsz = nd.sum(raw, rlab, range(1, rn + 1))
        for i in range(1, rn + 1):
            if rsz[i - 1] < 25:
                continue
            sl = robj[i - 1]
            piece = rlab[sl] == i
            hits = [k for k, fm in enumerate(fmasks) if (fm[sl] & piece).any()]
            if len(hits) > 1:
                continue                                   # touches two figures: leave it to the figure masks
            k = hits[0] if hits else min(range(len(figs)), key=lambda k: abs((figs[k]['x0'] + figs[k]['x1']) / 2 - (sl[1].start + sl[1].stop) / 2))
            if not hits and (sl[1].stop >= raw.shape[1] - 2 or sl[1].start <= 1):
                continue                                   # a free piece cut by the sheet's edge (P2's rope let go)
            if not hits and rsz[i - 1] < 300:                 # a free scrap (half a faint rope): not worth a floating bit
                continue
            if not hits and not (figs[k]['x0'] - 60 <= (sl[1].start + sl[1].stop) / 2 <= figs[k]['x1'] + 60):
                continue
            extra[k][sl] |= piece
            fg = figs[k]
            fg['x0'], fg['x1'] = min(fg['x0'], sl[1].start), max(fg['x1'], sl[1].stop)
            fg['y0'], fg['y1'] = min(fg['y0'], sl[0].start), max(fg['y1'], sl[0].stop)
    out = []
    for fg, fm, ex in zip(figs, fmasks, extra):
        pad = 6
        y0, x0 = max(0, fg['y0'] - pad), max(0, fg['x0'] - pad)
        y1, x1 = min(alpha.shape[0], fg['y1'] + pad), min(alpha.shape[1], fg['x1'] + pad)
        a = drop_crumbs(np.where(fm, alpha, 0)[y0:y1, x0:x1], edge_px=pad + 3)
        a = np.maximum(a, np.where(nd.binary_dilation(ex, iterations=1), alpha, 0)[y0:y1, x0:x1])   # (thin parts kept)
        im = Image.fromarray((np.dstack([rgb[y0:y1, x0:x1], a]) * 255).astype(np.uint8), 'RGBA')
        out.append(im.crop(im.getbbox()))
    return out


def sources(cid):
    pre = f'sprite_{cid}_'
    return [f for f in sorted(os.listdir(SRC)) if f.startswith(pre) and f.endswith('.jpg')]


def sheet_path(sp, cid, code):
    """the Flow sheet for a spec code: '_src' renames, '_srcdir' another folder (relative to the repo), .jpg or .png"""
    base = os.path.join(os.path.join(ROOT, sp['_srcdir']) if sp.get('_srcdir') else SRC,
                        f"sprite_{sp.get('_src', {}).get(code, cid + '_' + code)}")
    return next((base + e for e in ('.jpg', '.png') if os.path.exists(base + e)), base + '.jpg')


def scan(ids):
    os.makedirs(SCAN, exist_ok=True)
    for cid in ids:
        rows = []
        for f in sources(cid):
            ims = cells_of(os.path.join(SRC, f))
            rows.append((f[len(f'sprite_{cid}_'):-4], ims))
            print(f'{cid} {rows[-1][0]}: {len(ims)} figures, heights {[im.height for im in ims]}', flush=True)
        th = 300
        W = max(sum(int(im.width * th / im.height) + 16 for im in ims) for _, ims in rows) + 110
        sheet = Image.new('RGB', (W, (th + 26) * len(rows)), (110, 110, 110))
        d = ImageDraw.Draw(sheet)
        for r, (code, ims) in enumerate(rows):
            y, x = r * (th + 26), 100
            d.text((4, y + 4), code, fill=(255, 255, 0))
            for k, im in enumerate(ims, 1):
                t = im.resize((max(1, int(im.width * th / im.height)), th))
                sheet.paste(t, (x, y + 24), t)
                d.text((x + 2, y + 4), f'{k} h{im.height}', fill=(255, 255, 255))
                x += t.width + 16
        sheet.save(os.path.join(SCAN, f'_{cid}.png'))


def _scales(sp, sheets):
    """per sheet, per figure: the factor that brings the standing figure to HEIGHT px"""
    out, sheet_s = {}, {}
    stand_codes = sp.get('_stand_sheets') or [c for c in sheets if _is_stand_sheet(c)]   # (Kawit band: no turnaround sheet)
    named = lambda c: [i for i, nm in enumerate(sp.get(c) or []) if nm] or list(range(len(sheets[c])))   # (a stray pair of boots is no ref)
    tgt = sp.get('_height') or HEIGHT or float(np.median([ims[i].height for c in stand_codes for i in
                                     (sp.get('_ref', {}).get(c) if not _is_stand_sheet(c) else named(c))
                                     for ims in [sheets[c]] if i < len(ims)]))
    for code, ims in sheets.items():
        refs = sp.get('_ref', {}).get(code)
        if refs is None and (code[:1] in 'EFGHW' or _is_stand_sheet(code)):
            refs = named(code)
        if not refs:
            continue
        hs = np.array([ims[i].height for i in refs if i < len(ims)], float)
        med = float(np.median(hs))
        sheet_s[code] = tgt / med
        out[code] = []
        for i, im in enumerate(ims):
            if i in refs and abs(im.height / med - 1) > OUTLIER and (code[:1] in 'EFGHW' or _is_stand_sheet(code)):
                out[code].append(tgt / im.height)          # a Flow slip: this one drawn bigger or smaller
            else:
                out[code].append(tgt / med)
    default = float(np.median(list(sheet_s.values()))) if sheet_s else 1.0
    # pose sheets with no upright figure (seated, reaching, rope) take the set's median sheet scale: checked by hat
    # brim width against the same view on the turnaround (us_c9 P1/P2 within ~5-10 %); shirt area and torso height
    # were tried and mislead (view- and posture-dependent), see NOTES_sprites.md
    for code, ims in sheets.items():
        if code not in out:
            out[code] = [default] * len(ims)
    return out, sheet_s, default, tgt


def prep(sp, nm, im):
    """per-cell clean-ups on the raw figure: '_recolour' {cell: [(rgb from, rgb to, Lab tol)]} (ba_child's grey mannequin
    limbs), '_flip' [cells] (a figure Flow drew facing the wrong way: mirrored so it follows the cell convention)"""
    for (src, dst, tol) in sp.get('_recolour', {}).get(nm, sp.get('_recolour', {}).get('*', [])):
        im = recolour(im, src, dst, tol)
    if nm in sp.get('_flip', ()):
        im = ImageOps.mirror(im)
    if nm[:2] in sp.get('_despill', ()) or nm in sp.get('_despill', ()):
        im = despill(im)
    return im


def despill(im):
    """(Dec 2, round 5) the key's olive-green spill between spread fingers and on broom straw: a pixel whose green is
    at least its red (less 5) and 20 over its blue has green pulled down to below the red, so it reads as a skin shadow.
    Khaki, straw and skin (green under red) and the blue / grey cloth (blue >= green) are untouched. '_despill' lists
    cell groups ('pn') or cells"""
    a = np.array(im.convert('RGBA')).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (a[..., 3] > 0) & (g >= r - 5) & (g > b + 20)
    a[..., 1] = np.where(m, np.minimum(g, np.maximum(r - 25, (r + b) // 2)), g)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def recolour(im, src, dst, tol):
    """pixels within `tol` (RGB distance) of `src` move by the offset dst - src (shading kept)"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    d = np.sqrt(((a[..., :3] - np.array(src, np.float32)) ** 2).sum(-1))
    w = np.clip((tol - d) / (0.35 * tol), 0, 1)[..., None]
    a[..., :3] = np.clip(a[..., :3] + w * (np.array(dst, np.float32) - np.array(src, np.float32)), 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def front_cell(sp, have):
    """the cell the head ratio is measured on: the drawn stand nearest bearing 0 (else ta1)"""
    sb = sorted((bearing_of(c, sp), c) for c in have if bearing_of(c, sp) is not None)
    return sp.get('_front') or (sb[0][1] if sb else ('ta1' if 'ta1' in have else None))


def body_h(sp, nm, im):
    """a standing pose holding something above the head (flag, hat, basket): the body's height, head-top to sole, in
    raw px: '_bodyh' {cell: px} read off the sheet, or '_bodyscale' [cells] found by head_fix.body_top"""
    if nm in sp.get('_bodyh', {}):
        return float(sp['_bodyh'][nm])
    if nm in sp.get('_bodyscale', ()):
        import head_fix as HF
        bt = HF.body_top(im)
        if bt is None:
            print(f'  !! {nm}: body top not found (give _bodyh)')
            return None
        return float(im.height - bt)
    return None


def _tops(sp, made, tgt):
    """'_headtop' {cell: row} plus '_standtop' [cells] (standing poses with a flag / hat / basket raised above the
    head: the head's top is the feet minus the set's standing height)"""
    t = dict(sp.get('_headtop', {}))
    for c in list(sp.get('_standtop', ())) + list(sp.get('_bodyh', {})) + list(sp.get('_bodyscale', ())):
        if c in made:
            t[c] = max(0, int(made[c].height - tgt * 1.0))
    return t


def head_pass(sp, cid, made, src_of, tgt):
    """(Dec 1) the head-scale fix (head_fix.py) over every cell of the set, then a renormalisation so the standing
    figure is tgt px again. '_headscale': 'auto' (k from the front stand cell when it measures under HEAD_MIN), a
    number, or None/absent (measured and logged only). '_headscale_src' {sheet code: k} overrides it per sheet (a v1
    sheet merged into a v2 set). '_neck' {cell: (row, x)} places a neck the search gets wrong (cell px before the fix);
    '_headtop' {cell: row} is the head's top when a raised hat / flag sits above it. Writes a neck check sheet
    ep3/cards_scan/_<id>_neck.png (red: the neck line found per cell)."""
    import head_fix as HF
    fc = front_cell(sp, made)
    out = {'front': fc, 'tgt': round(tgt, 2)}
    mode = sp.get('_headscale')
    # the ratio means something only on a view near the front ('_front' forces a cell; a set whose nearest drawn stand
    # is past 50 degrees, or that has none, takes its k from the spec: the scene log's concept measure)
    if fc is not None and not sp.get('_front') and (bearing_of(fc, sp) or 0) > 50:
        fc = None
    out['front'] = fc
    if fc is None and mode in (None, 'auto'):
        return out
    tops = _tops(sp, made, tgt)
    r0 = HF.ratio(made[fc], hs=tgt, top=tops.get(fc)) if fc else 0.0
    # '_headtarget': a hatted set is measured to the hat's crown, so it aims lower (6.8 with a hat ~ 7.2 bare)
    tg = sp.get('_headtarget', HEAD_TARGET)
    k = (max(0.8, HF.k_for(r0, tg)) if r0 < HEAD_MIN - (HEAD_TARGET - tg) else 1.0) if mode == 'auto' else (float(mode) if mode else 1.0)
    per = sp.get('_headscale_src', {})
    out.update(before=round(r0, 2), k=round(k, 3), k_src=per)
    neck_sheet(sp, cid, made, tgt)
    ks = {nm: per.get(src_of.get(nm), k) for nm in made}
    if all(abs(v - 1) < 1e-3 for v in ks.values()):
        out['after'] = out['before']
        out['renorm'] = 1.0
        return out
    hs0 = {nm: made[nm].height for nm in made}
    for nm in list(made):
        if abs(ks[nm] - 1) > 1e-3 and nm in sp.get('_headrot', {}):
            # (Dec 2, round 6) a head bowed far forward (bal_man pj2): no level neck line separates the face from the
            # shoulders, so the cell is turned upright by '_headrot' {cell: degrees ccw}, fixed, and turned back
            r = made[nm].rotate(sp['_headrot'][nm], resample=Image.BICUBIC, expand=True)
            r = HF.fix(r, ks[nm], hs=tgt).rotate(-sp['_headrot'][nm], resample=Image.BICUBIC, expand=True)
            made[nm] = r.crop(r.getbbox())
        elif abs(ks[nm] - 1) > 1e-3:
            made[nm] = HF.fix(made[nm], ks[nm], hs=tgt, top=tops.get(nm), nk=sp.get('_neck', {}).get(nm))
    # renormalise on the drawn stand cells (the hook sizes every card by cell h / stand h)
    stand = [nm for nm in made if bearing_of(nm, sp) is not None] or         [nm for nm in made if src_of.get(nm) and (_is_stand_sheet(src_of[nm]) or src_of[nm][:1] in 'EFGHW')]
    stand = stand or list(made)
    # (Dec 2, round 5) '_renorm_cells': a set with no stand cells (bal_man) renormalises on ALL its cells, so new pose
    # sheets would shift the old cells' size: name the cells the renormalisation is measured on
    stand = [nm for nm in sp.get('_renorm_cells', ()) if nm in made] or stand
    if sp.get('_renorm') == 'per_k':
        # (Dec 2) each head-scale group (cells sharing one k) is renormalised on its OWN stand cells (else its walk
        # cells, else all its cells), so a head-fixed T sheet added to a set whose other sheets keep k 1 (porter98_m)
        # or another k (v1 / v2 sheets) does not resize the rest: every group's standing figure is tgt px again
        rns = {}
        for kv in sorted({round(v, 4) for v in ks.values()}):
            grp = [nm for nm in made if round(ks[nm], 4) == kv]
            ref = [nm for nm in grp if nm in stand and (bearing_of(nm, sp) is not None)] or \
                [nm for nm in grp if src_of.get(nm) and src_of[nm][:1] in 'EFGHW'] or grp
            rns[kv] = 1.0 / float(np.median([made[nm].height / hs0[nm] for nm in ref]))
        for nm in made:
            rn_ = rns[round(ks[nm], 4)]
            im = made[nm]
            made[nm] = im.resize((max(1, round(im.width * rn_)), max(1, round(im.height * rn_))), Image.LANCZOS)
        rn = {f'{kv:g}': round(v, 5) for kv, v in rns.items()}
    else:
        shrink = float(np.median([made[nm].height / hs0[nm] for nm in stand]))
        rn = 1.0 / shrink
        for nm in made:
            im = made[nm]
            made[nm] = im.resize((max(1, round(im.width * rn)), max(1, round(im.height * rn))), Image.LANCZOS)
        rn = round(rn, 5)
    out['after'] = round(HF.ratio(made[fc], hs=tgt), 2) if fc else None
    out['renorm'] = rn
    print(f'  {cid} head fix k {k:.3f} {per or ""}: front {fc} {r0:.2f} -> {out["after"]} heads; renorm {rn}', flush=True)
    return out


def neck_sheet(sp, cid, made, tgt):
    import head_fix as HF
    th = 260
    names = sorted(made)
    W = sum(int(made[n].width * th / tgt) + 10 for n in names) + 10
    sheet = Image.new('RGB', (max(200, W), th + 40), (0, 160, 0))
    d = ImageDraw.Draw(sheet)
    x = 10
    for n in names:
        im = made[n]
        nk = sp.get('_neck', {}).get(n)
        r = HF.neck(im, hs=tgt, top=_tops(sp, made, tgt).get(n))
        sc = th / tgt
        t = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))))
        y0 = 30 + th - t.height
        sheet.paste(t, (x, y0), t)
        if r or nk:
            ny = (nk[0] if nk else r[0]) * sc + y0
            d.line([x, ny, x + t.width, ny], fill=(255, 0, 0), width=2)
        d.text((x, 4), n, fill=(255, 255, 255))
        x += t.width + 10
    sheet.save(os.path.join(SCAN, f'_{cid}_neck.png'))


def cut(spec, ids):
    for cid in ids:
        sp = spec[cid]
        d = os.path.join(OUT, f'c_{cid}')
        os.makedirs(os.path.join(d, 'src'), exist_ok=True)
        sheets = {}
        for code, names in list(sp.items()):
            if code.startswith('_'):
                continue
            names = _names(code, names)
            sp[code] = names
            # '_src' {code: sheet}: a sheet shared between sets (Kawit: band98_B5 = four musicians from behind, ph98_C)
            p = sheet_path(sp, cid, code)
            shutil.copy2(p, os.path.join(d, 'src', code + os.path.splitext(p)[1]))
            ims = cells_of(p, expect=len(names), splitx=sp.get('_splitx', {}).get(code, ()))
            if len(ims) != len(names):
                print(f'  !! {cid} {code}: {len(ims)} figures, spec has {len(names)}')
            sheets[code] = ims
        if sp.get('_creature'):                         # an animal: one scale for every sheet, no human height
            rc, ri = sp['_creature']['ref']
            k_ = sp['_creature']['px'] / sheets[rc][ri].height
            scales = {c: [k_] * len(ims) for c, ims in sheets.items()}
            sheet_s, default, tgt = {c: k_ for c in sheets}, k_, float(sp['_creature']['px'])
        else:
            scales, sheet_s, default, tgt = _scales(sp, sheets)
        cells, have, made, prescale, src_of = [], set(), {}, {}, {}
        for code, ims in sheets.items():
            for i, (im, nm) in enumerate(zip(ims, sp[code])):
                if not nm:
                    continue
                im = prep(sp, nm, im)                                     # (recolour, flip a wrong-way figure)
                s = scales[code][i] * sp.get('_cellscale', {}).get(nm, 1.0)   # (a pose Flow drew small to fit a raised flag)
                bh = body_h(sp, nm, im)
                if bh:                                   # (Dec 1) body measured head-top to sole: scaled to the standing height
                    s = tgt / bh * sp.get('_cellscale', {}).get(nm, 1.0)
                im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
                made[nm], prescale[nm], src_of[nm] = im, s, code
        hf = head_pass(sp, cid, made, src_of, tgt)                       # (Dec 1) the head-scale fix, then one adult height
        for nm, srcnm in sp.get('_mirror', {}).items():     # mirrored cells (opposite leg forward)
            made[nm] = ImageOps.mirror(made[srcnm])
        for nm, im in sorted(made.items()):
            im.save(os.path.join(d, nm + '.png'))
        fists = {}
        if sp.get('_rope'):                               # (Dec 1) rope-pull cells without the drawn rope: <cell>n.png
            from officer_rope_cells import erase_thin_rope
            for nm in sp['_rope']:
                if nm in made:
                    _, _, fists[nm] = erase_thin_rope(os.path.join(d, nm + '.png'), os.path.join(d, nm + 'n.png'))
                    made[nm + 'n'] = Image.open(os.path.join(d, nm + 'n.png'))
            print(f'  {cid} rope erased, fists {fists}', flush=True)
        for nm, im in sorted(made.items()):
            if nm in have:
                continue
            cells.append(dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height)))
            have.add(nm)
        json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
        for f in os.listdir(d):                                   # cells a re-cut no longer makes
            if f.endswith('.png') and f[:-4] not in have:
                os.remove(os.path.join(d, f))
        if sp.get('_creature'):
            st = dict(stand=sp['_creature'].get('stand', 'ps1'), creature=True, note='Ep 3 creature set cut by '
                      f'ep3/tools/cut_cards_ep3.py; one scale for every sheet ({default:.3f}, the perched side bird '
                      f'{tgt:.0f}px); no walk kit or turn table', faces={c: drawn_facing(c, sp.get('_faces', {})) for c in sorted(have)},
                      flaps={g: sorted((c for c in have if c[:2] == g), key=lambda c: int(c[2:])) for g in sorted({c[:2] for c in have})},
                      walk_notes=sp.get('_notes', []), scale_log={'_all': round(default, 3)},
                      m_per_px={g: round(v, 6) for g, v in sp['_creature'].get('m_per_px', {}).items()})
            json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
            print(cid, len(cells), 'cells (creature); scale', round(default, 3), flush=True)
            continue
        sb = sorted((bearing_of(c, sp), c) for c in have if bearing_of(c, sp) is not None)
        stand = sp.get('_stand') or (sb[0][1] if sb else next((c for c in ('ta1', 'tb2', 'tb1', 'pa1') if c in have), sorted(have)[0]))
        st = dict(stand=stand, widen={}, note='Ep 3 Flow sheets cut by ep3/tools/cut_cards_ep3.py; heights normalised '
                  f'to {tgt:.0f}px standing; walk lists in cycle order',
                  poses={c: c for c in sorted(have) if c.startswith('p')})
        st.update(facing_data(sp, have))
        walks = sp.get('_walks', {})
        for k, pre in (('walk_side', 'e'), ('walk_away', 'f'), ('walk_toward', 'g'), ('walk_away34', 'h'), ('walk', 'w')):
            fr = walks.get(k) or sorted((c for c in have if c[0] == pre), key=lambda c: (c[1], int(c[2:])))
            if len(fr) >= 2:
                st[k] = fr
        st.setdefault('walk', st.get('walk_side') or [c for c in ('ta2',) if c in have] or [stand])
        if sp.get('_notes'):                                   # shown by sprite_tester's coverage sheet
            st['walk_notes'] = sp['_notes']
        if sp.get('_seated'):
            st['poses']['seated'] = sp['_seated']
        st['scale_log'] = {k: round(v, 3) for k, v in sheet_s.items()}
        st['scale_log']['_default'] = round(default, 3)
        st['cell_scale'] = {k: round(v, 5) for k, v in sorted(prescale.items())}     # (leg_swap.kits repeats the cut exactly)
        st['headfix'] = hf
        if not sb:                                             # no plain standing cell: the body height itself
            st['stand_h'] = round(tgt, 1)
        if sp.get('_height_m'):
            st['height_m'] = sp['_height_m']
        if fists:                                  # px in the <cell>n.png (x, y down): where the 3D rope should end
            st['fist'] = {k: (list(v) if v else None) for k, v in fists.items()}
        if sp.get('_hand'):                        # (Dec 2, round 5) hand points measured on the cut cells, cell px (x, y
            st['hand'] = {k: [list(p) for p in v] for k, v in sp['_hand'].items() if k in have}   # down): as leaflet_hands
        json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
        print(cid, len(cells), 'cells; sheet scales', st['scale_log'], flush=True)


def drawn_facing(cell, faces):
    """which way a cell's drawing looks: the spec's '_faces' entry, else the cell convention"""
    if cell in faces:
        return faces[cell]
    return {'ta1': 'front', 'tb2': 'back', 'tb3': 'left', 's000': 'front', 's180': 'back'}.get(
        cell, 'back' if cell[:1] == 'f' else 'front' if cell[:1] == 'g' else 'right')


def _signed(pairs, faces):
    """[(bearing, cell)] -> the hook's signed table [a, cell, flip]: a = -b drawn facing image-right, +b its mirror
    (a cell drawn 'left' the other way round); 0 and 180 once, never mirrored"""
    out = []
    for b, c in sorted(pairs):
        if b <= 0.01 or b >= 179.99:
            out.append([0 if b <= 0.01 else 180, c, False])
            continue
        left = drawn_facing(c, faces) == 'left'
        out.append([-b, c, left])
        out.append([b, c, not left])
    return out


def facing_data_v3(sp, have):
    """facing v3: the 16-direction stand table from the drawn s-cells, pose tables from '_bearings'"""
    faces = dict(sp.get('_faces', {}))
    drawn = sorted((bearing_of(c, sp), c) for c in have if bearing_of(c, sp) is not None)
    pb = {}
    for c, b in sp.get('_bearings', {}).items():
        if c in have:
            pb.setdefault(c[:2], []).append((float(b), c))
    allf = {c: drawn_facing(c, faces) for c in sorted(have)}
    return dict(facing=3, bearings=[b for b, _ in drawn], stand_cells={f'{b:g}': c for b, c in drawn},
                # a 22.5-degree slot with no drawn bearing within half a step (11.25) is missing: the picker shows the nearest
                missing=[f'{b:g}' for b in V3_SLOTS if not drawn or min(abs(b - d) for d, _ in drawn) > 11.25],
                turn=_signed(drawn, faces), pose_bearings={g: _signed(v, faces) for g, v in sorted(pb.items())},
                faces=allf)


def facing_data(sp, have):
    """the turn table and the 'faces' map, as in the Ep 2 cutter (facing v3 when the set has T-sheet cells)"""
    if sp.get('_facing') == 3 or any(bearing_of(c, sp) is not None for c in have):
        return facing_data_v3(sp, have)
    faces = dict(sp.get('_faces', {}))
    turn = [[0, 'ta1', False]] if 'ta1' in have else []
    want = {-45: ('right', ('ta2', 'tb3')), 45: ('left', ('tb3', 'ta2')), -90: ('right', ('ta3',)), 90: ('left', ('ta3',)),
            -135: ('right', ('tb1',)), 135: ('left', ('tb1',))}
    for ang in (-45, -90, 90, 45, -135, 135):
        side, prefs = want[ang]
        c = next((c for c in prefs if c in have), None)
        if c:
            turn.append([ang, c, drawn_facing(c, faces) not in (side, 'front', 'back')])
    if 'tb2' in have:
        turn.append([180, 'tb2', False])
    allf = {c: drawn_facing(c, faces) for c in sorted(have)}
    out = dict(turn=turn, faces=allf, facing=2)
    pb = {}
    for c, b in sp.get('_bearings', {}).items():           # (Dec 1) pose groups by drawn bearing on a v2 set too (us_c9 P5-P8)
        if c in have:
            pb.setdefault(c[:2], []).append((float(b), c))
    if pb:
        out['pose_bearings'] = {g: _signed(v, faces) for g, v in sorted(pb.items())}
    return out


def patch(spec, ids):
    for cid in ids:
        d = os.path.join(OUT, f'c_{cid}')
        if not os.path.exists(os.path.join(d, 'set.json')):
            continue
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        have = {f[:-4] for f in os.listdir(d) if f.endswith('.png')}
        st.update(facing_data(spec.get(cid, {}), have))
        json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
        print(cid, 'patched', st['turn'], flush=True)


if __name__ == '__main__':
    mode, ids = sys.argv[1], sys.argv[2:] or IDS
    if mode == 'scan':
        scan(ids)
    else:
        sys.path.insert(0, HERE)
        from cards_spec_ep3 import SPEC
        if mode == 'patch':
            patch(SPEC, ids)
        else:
            cut(SPEC, [i for i in ids if i in SPEC])
            # the opposite-leg walk frames ('_legswap') are made from the sheets by leg_swap.py after every cut
            from leg_swap import kits
            kits([i for i in ids if SPEC.get(i, {}).get('_legswap')])
            # (Dec 1) then the pose-guide / hand-seeded leg swaps from the cut cells (leg_guide_jobs.py)
            from leg_guide_jobs import JOBS as GJOBS
            from leg_guide import kits as gkits
            if any(i in GJOBS for i in ids):
                gkits([i for i in ids if i in GJOBS])
