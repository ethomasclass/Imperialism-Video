"""Cut the Ep 2 Flow sprite sheets (up to 5 figures per 16:9 image on #00FF00) into card cells for render/cards_hook.py.

  python ep2/tools/cut_cards_ep2.py scan            -> a numbered contact sheet per character in ep2/cards_scan/
                                                       (to write cards_spec_ep2.py from)
  python ep2/tools/cut_cards_ep2.py cut [id ...]   -> cells into tests/lookdev/assets/sprites/c_<id>/ + cells.json + set.json
  python ep2/tools/cut_cards_ep2.py patch [id ...] -> only rewrite set.json's facing data ('facing': 2, 'faces', the turn
                                                       table's flips) from the spec, keeping the cells (and, for the
                                                       hand-made extras sets, their own turn tables)
Facing (audit of Nov 28, ep2/blender/NOTES_facings.md): every walk and pose is meant to be drawn heading image-right,
ta2/ta3/tb1 turned right, tb3 turned left; a spec's '_faces' lists the cells Flow drew the other way. set.json gets
'facing': 2, which switches render/cards_hook.py to its bearing-based walk choice (Ep 1 sets keep the old one).

Reuses the keyer of tests/lookdev/cut_sets.py (key, drop_lines); only the 3-figure cap and the code-to-cell mapping differ.
Sources: C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in/poster_<id>_<code>.jpg (Flow project
"Nov 27 - 16:48"). cards_spec_ep2.py maps each sheet's figures, left to right, to cell names; None skips a figure (an
off-angle walk frame, a duplicate view).
"""
import json, os, sys, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'lookdev'))
from cut_sets import key, drop_lines  # noqa: E402

SRC = 'C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in'
OUT = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SCAN = os.path.join(ROOT, 'ep2', 'cards_scan')
IDS = ['garcia', 'mambi2', 'mambi', 'us_inf', 'roosevelt', 'rider', 'buffalo', 'spanish', 'port_off', 'newsboy',
       'pressman', 'proctor', 'farm_w', 'farm_m']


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
    """Figures that touch (a flag over a neighbour, a machine part) merge into one blob. Their feet don't: find the
    leg groups in the bottom band of the figures, and cut between them at the emptiest column."""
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
    """No green fringe (Ellis saw a green glow round Garcia's head, Nov 27). Three causes, three fixes:
    1) spill: edge pixels keep some green -> clamp green to max(red, blue) wherever it leads (no sprite is green);
    2) the key's soft edge sits half on the screen -> pull the alpha in by one pixel;
    3) the transparent pixels still hold the screen's green, and Blender's smooth filtering blends it into the edge ->
       fill every transparent pixel's colour with its nearest solid pixel's colour."""
    rgb = rgb.copy()
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rgb[..., 1] = np.minimum(g, np.maximum(r, b))
    alpha = nd.grey_erosion(alpha, size=(3, 3))
    solid = alpha > 0.6
    if solid.any():
        _, (iy, ix) = nd.distance_transform_edt(~solid, return_indices=True)
        rgb = np.where(solid[..., None], rgb, rgb[iy, ix])
    return rgb, alpha


def drop_crumbs(a, frac=0.04, gap=8, edge_px=2):
    """bits of a neighbour (a rifle muzzle, the tail of the next man's flag) left in a figure's box after the split:
    drop solid pieces under frac of the figure's main piece that lie more than gap px from it, or that are cut off
    by the box's side (a neighbour's flag tail, sliced by split_by_legs)"""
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


def cells_of(path, expect=None):
    rgb, alpha = key(path)
    rgb, alpha = clean_edges(rgb, alpha)
    lab, figs = figures(alpha)
    if expect and len(figs) < expect:
        res = split_by_legs(alpha, expect)
        if res:
            lab, figs = res
    out = []
    for fg in figs:
        m = nd.binary_dilation(np.isin(lab, fg['ids']), iterations=2)
        a = np.where(m, alpha, 0)
        pad = 6
        y0, x0 = max(0, fg['y0'] - pad), max(0, fg['x0'] - pad)
        y1, x1 = min(alpha.shape[0], fg['y1'] + pad), min(alpha.shape[1], fg['x1'] + pad)
        im = Image.fromarray((np.dstack([rgb[y0:y1, x0:x1], drop_crumbs(a[y0:y1, x0:x1], edge_px=pad + 3)]) * 255).astype(np.uint8), 'RGBA')
        out.append(im.crop(im.getbbox()))
    return out


def sources(cid):
    pre = f'poster_{cid}_'
    return [f for f in sorted(os.listdir(SRC)) if f.startswith(pre) and f.endswith('.jpg')
            and '_lever' not in f and '_bad' not in f and f[len(pre):-4][:1] in 'AEFGHP']


def scan(ids):
    os.makedirs(SCAN, exist_ok=True)
    for cid in ids:
        rows = []
        for f in sources(cid):
            ims = cells_of(os.path.join(SRC, f))
            rows.append((f[len(f'poster_{cid}_'):-4], ims))
            print(f'{cid} {rows[-1][0]}: {len(ims)} figures', flush=True)
        th = 180
        W = max(sum(int(im.width * th / im.height) + 12 for im in ims) for _, ims in rows) + 110
        sheet = Image.new('RGB', (W, (th + 22) * len(rows)), (110, 110, 110))
        d = ImageDraw.Draw(sheet)
        for r, (code, ims) in enumerate(rows):
            y, x = r * (th + 22), 100
            d.text((4, y + 4), code, fill=(255, 255, 0))
            for k, im in enumerate(ims, 1):
                t = im.resize((max(1, int(im.width * th / im.height)), th))
                sheet.paste(t, (x, y + 20), t)
                d.text((x + 2, y + 4), str(k), fill=(255, 255, 255))
                x += t.width + 12
        sheet.save(os.path.join(SCAN, f'_{cid}.png'))


def cut(spec, ids):
    for cid in ids:
        d = os.path.join(OUT, f'c_{cid}')
        os.makedirs(os.path.join(d, 'src'), exist_ok=True)
        cells, have = [], set()
        for code, names in spec[cid].items():
            if code.startswith('_'):
                continue
            p = os.path.join(SRC, f'poster_{cid}_{code}.jpg')
            shutil.copy2(p, os.path.join(d, 'src', f'{code}.jpg'))
            ims = cells_of(p, expect=len(names))
            if len(ims) != len(names):
                print(f'  !! {cid} {code}: {len(ims)} figures, spec has {len(names)}')
            for im, nm in zip(ims, names):
                if not nm:
                    continue
                im.save(os.path.join(d, nm + '.png'))
                cells.append(dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height)))
                have.add(nm)
        json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
        for f in os.listdir(d):                                   # cells a re-cut no longer makes (a dropped frame)
            if f.endswith('.png') and f[:-4] not in have:
                os.remove(os.path.join(d, f))
        stand = next((c for c in ('ta1', 'tb2', 'tb1', 'pa1') if c in have), sorted(have)[0])
        st = dict(stand=stand, widen={}, note='Ep 2 Flow sheets cut by ep2/tools/cut_cards_ep2.py',
                  poses={c: c for c in sorted(have) if c.startswith('p')})
        st.update(facing_data(spec[cid], have))
        for k, pre in (('walk_side', 'e'), ('walk_away', 'f'), ('walk_toward', 'g'), ('walk_away34', 'h'), ('walk', 'w')):
            fr = sorted((c for c in have if c[0] == pre), key=lambda c: (c[1], int(c[2:])))
            if len(fr) >= 2:
                st[k] = fr
        st.setdefault('walk', st.get('walk_side') or [c for c in ('ta2',) if c in have] or [stand])
        json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
        print(cid, len(cells), 'cells', flush=True)


def drawn_facing(cell, faces):
    """which way a cell's drawing looks: the spec's '_faces' entry, else the cell convention"""
    if cell in faces:
        return faces[cell]
    return {'ta1': 'front', 'tb2': 'back', 'tb3': 'left'}.get(cell, 'back' if cell[:1] == 'f' else
                                                            'front' if cell[:1] == 'g' else 'right')


def facing_data(sp, have):
    """the turn table (bearing of the figure's facing from the lens -> cell, mirror) and the 'faces' map. Bearings as
    the hook measures them: 0 faces the lens, -90 faces image-right, +90 image-left, 180 away. A 3/4 or profile cell
    is mirrored whenever its drawing looks the other way from the bearing it stands in for."""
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
    return dict(turn=turn, faces=allf, facing=2)


def patch(spec, ids):
    """set.json facing data only. A hand-made set (the extras: its turn table names pose cells) keeps its turn table."""
    for cid in ids:
        d = os.path.join(OUT, f'c_{cid}')
        if not os.path.exists(os.path.join(d, 'set.json')):
            continue
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        have = {f[:-4] for f in os.listdir(d) if f.endswith('.png')}
        fd = facing_data(spec.get(cid) or spec.get(cid.rsplit('_', 1)[0], {}), have)
        if any(t[1][:1] not in 't' for t in st.get('turn', [])) or not fd['turn']:
            fd.pop('turn')                                    # hand-made: keep its own table
        st.update(fd)
        json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
        print(cid, 'patched', 'turn' in fd and st['turn'], flush=True)


if __name__ == '__main__':
    mode, ids = sys.argv[1], sys.argv[2:] or IDS
    if mode == 'scan':
        scan(ids)
    else:
        sys.path.insert(0, HERE)
        from cards_spec_ep2 import SPEC
        if mode == 'patch':
            patch(SPEC, ids)
        else:
            cut(SPEC, [i for i in ids if i in SPEC])
