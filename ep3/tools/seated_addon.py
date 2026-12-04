"""Seated add-on sets (Dec 1): the Faneuil Hall audience seen from behind (ch 6-7). The Ep 2 Park Row sets c_nyc_gent /
c_nyc_woman (cut by the Ep 2 cutter, left untouched) are copied to c_<base>_sit and get the seated cells ps1-3 cut from
the Flow sheet sprite_<base>_P1sit.jpg (figures: ~135, 90, 180, each on a folding chair).

  python ep3/tools/seated_addon.py [nyc_gent nyc_woman]

- Scale: the hook sizes a seated card by the person kit's head height (seat_h), so the px scale only has to look right
  beside the standing cells: each seated figure (with its chair) is 0.80 x the base set's standing height. Checked for
  the gent against the top hat's crown width on the base tb2 (0.73 by width, 0.726 by the rule); the woman's head was
  drawn the same size as standing, so by width she would be as tall seated as standing: the body rule wins.
- No head-scale fix: these cells must match the Ep 2 set they join (gent 5.7, woman 5.4 heads, measured on ta1).
- set.json: the base's, plus poses ps1-3, poses.seated = 'ps', facing 3 with the base's 8-entry turn table (same
  [a, cell, flip] form), stand_cells / bearings from it, and pose_bearings.ps (the hook picks the nearest seated view).
- (Dec 2) the leaflet pass, round 3 sheets sprite_<base>_sit_PP_r3.jpg / _PP2_r3.jpg (TOPUPS_R3_LOG.md), seated on the
  same chairs, three pose groups by bearing: pr = holding / reading the leaflet (two pinches at the chest; PP2 f1 holds
  it up at the shoulders), po = offering (arm out, pinch), pt = taking (arm out, open palm up). Every reach goes to
  image-right as drawn except PP2 f3 (turned to image-left, filed 'left'): the hook's mirror gives the other side.
  The same scale rule per sheet (0.80 x standing). PP2 f1's cream sheet (Flow drew it although the prompt said no
  paper; the leaflet is a 3D prop) is keyed out: cream pixels clear of the collar column.
- (Dec 2, round 4; TOPUPS_R4_LOG.md) `python ep3/tools/seated_addon.py r4` ADDS cells to the existing c_<base>_sit sets
  (no rebuild: their set.json keeps ch67's `hand` / `chair_x`), same 0.80 x standing rule per sheet:
    gent AP_r4 -> pc1-3 applauding at ~125 (hands apart / together / apart: a pc cycle group, step pc1 pc2 pc3 pc2);
    woman PP2_r4 -> pr2 reading at 180 (f2 / f3 offer / take came out ~125 again, duplicates of po1 / pt1: not cut).
  and makes c_nyc_boater_sit from the gent's BT_r4 (the seated man in a straw boater and cream linen suit, hands on
  knees): ps1 ~120, ps2 90, ps3 180, a seated-only set laid out like aud_variants' c_fh_gent_* (stand = ps1, stand_h =
  the gent's standing px, no turn table / walks / stand_cells), so a crowd can cast him as the real-drawn boater.
"""
import json, os, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cut_cards_ep3 import cells_of, SRC, OUT, _signed   # noqa: E402

SEATED = 0.80
CELLS = [('ps1', 135.0), ('ps2', 90.0), ('ps3', 180.0)]
# (Dec 2) leaflet sheets: sheet suffix -> [(cell, drawn bearing, drawn facing)] left to right
LEAFLET = {
    'nyc_gent': {'PP_r3': [('pr1', 130.0, 'right'), ('po1', 130.0, 'right'), ('pt1', 130.0, 'right')],
                 'PP2_r3': [('pr2', 180.0, 'back'), ('po2', 160.0, 'right'), ('pt2', 165.0, 'left')]},
    'nyc_woman': {'PP_r3': [('pr1', 125.0, 'right'), ('po1', 120.0, 'right'), ('pt1', 120.0, 'right')]},
}
PAINT = {('nyc_gent', 'PP2_r3', 0): 'paper'}
# (Dec 2, round 4) incremental add-ons: sheet suffix -> [(cell, bearing, facing) or None (not cut)] left to right
R4 = {
    'nyc_gent': {'AP_r4': [('pc1', 125.0, 'right'), ('pc2', 125.0, 'right'), ('pc3', 125.0, 'right')]},
    'nyc_woman': {'PP2_r4': [('pr2', 180.0, 'back'), None, None]},
}
BOATER = ('nyc_gent', 'BT_r4', [('ps3', 180.0, 'back'), ('ps1', 120.0, 'right'), ('ps2', 90.0, 'right')])


def paint_paper(im):
    """PP2 f1: the cream sheet held up at the shoulders, keyed out (rows 20-40 % of the figure, outside the collar's
    middle third); its antialiased rim (cream-ish, part alpha) goes with it"""
    import numpy as np
    from scipy import ndimage as nd
    a = np.asarray(im.convert('RGBA')).astype(np.int32)
    h, w = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    cream = (r > 195) & (g > 185) & (b > 140) & (r - b < 75) & (a[..., 3] > 0)
    box = np.zeros_like(cream)
    box[int(0.20 * h):int(0.40 * h), :] = True
    box[:, int(0.36 * w):int(0.64 * w)] = False
    m = cream & box
    m = nd.binary_dilation(m, iterations=2) & box & (((r + g + b) > 480) | (a[..., 3] < 200))
    out = a.copy()
    out[..., 3][m] = 0
    print(f'  paper painted out: {int(m.sum())} px')
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


def build(base):
    src, dst = os.path.join(OUT, f'c_{base}'), os.path.join(OUT, f'c_{base}_sit')
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    st = json.load(open(os.path.join(dst, 'set.json'), encoding='utf-8'))
    cells = json.load(open(os.path.join(dst, 'cells.json'), encoding='utf-8'))
    stand_h = next(c['h'] for c in cells if c['name'] == st['stand'])
    sheet = os.path.join(SRC, f'sprite_{base}_P1sit.jpg')
    shutil.copy2(sheet, os.path.join(dst, 'src', 'P1sit.jpg'))
    figs = cells_of(sheet, expect=3)
    med = sorted(f.height for f in figs)[1]
    k = SEATED * stand_h / med
    for (nm, b), im in zip(CELLS, figs):
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        im.save(os.path.join(dst, nm + '.png'))
        cells = [c for c in cells if c['name'] != nm] + [dict(name=nm, group='ps', w=im.width, h=im.height, ref=float(im.height))]
        st['poses'][nm] = nm
        st['faces'][nm] = 'back' if b >= 179 else 'right'
    st['poses']['seated'] = 'ps'
    pbs = {'ps': [(b, nm) for nm, b in CELLS]}
    for code, row in LEAFLET.get(base, {}).items():
        sheet = os.path.join(SRC, f'sprite_{base}_sit_{code}.jpg')
        shutil.copy2(sheet, os.path.join(dst, 'src', code + '.jpg'))
        figs = cells_of(sheet, expect=len(row))
        med = sorted(f.height for f in figs)[len(figs) // 2]
        kk = SEATED * stand_h / med
        for i, ((nm, b, face), im) in enumerate(zip(row, figs)):
            if PAINT.get((base, code, i)) == 'paper':
                im = paint_paper(im)
                im = im.crop(im.getbbox())
            im = im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS)
            im.save(os.path.join(dst, nm + '.png'))
            cells = [c for c in cells if c['name'] != nm] + [dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height))]
            st['poses'][nm] = nm
            st['faces'][nm] = face
            pbs.setdefault(nm[:2], []).append((b, nm))
        print(f'c_{base}_sit: {code} -> {[r[0] for r in row]} at scale {kk:.3f}')
    # facing v3 on the base's v2 turn table (same signed [a, cell, flip] entries)
    bs = {}
    for a, c, fl in st['turn']:
        if not fl:
            bs[abs(a)] = c
    st.update(facing=3, bearings=sorted(bs), stand_cells={f'{b:g}': c for b, c in sorted(bs.items())},
              missing=[f'{b:g}' for b in (0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180) if min(abs(b - d) for d in bs) > 11.25],
              pose_bearings={g: _signed(v, st['faces']) for g, v in sorted(pbs.items())})
    st['note'] = st.get('note', '') + f' | Ep 3 seated add-on (ep3/tools/seated_addon.py): ps1-3 from P1sit at {k:.3f}'
    st.setdefault('walk_notes', []).append('ps1-3 seated on a folding chair (~135, 90, 180): the Faneuil Hall audience from behind')
    if base in LEAFLET:
        st['walk_notes'].append('leaflet (seated, round 3): ' + '; '.join(f'{g} ' + '/'.join(f'{b:g}' for b, _ in sorted(v))
                                for g, v in sorted(pbs.items()) if g != 'ps') +
                                ' (pr hold / read, po offer, pt take; reaches drawn to image-right, pt2 to image-left: mirror for the other side)')
    json.dump(sorted(cells, key=lambda c: c['name']), open(os.path.join(dst, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(dst, 'set.json'), 'w'), indent=1)
    print(f'c_{base}_sit: ps1-3 at scale {k:.3f} (seated {SEATED} x stand {stand_h}px)')


def add_r4(base):
    """add the round 4 cells to c_<base>_sit in place (set.json's other entries, e.g. ch67's hand points, kept)"""
    dst = os.path.join(OUT, f'c_{base}_sit')
    st = json.load(open(os.path.join(dst, 'set.json'), encoding='utf-8'))
    cells = json.load(open(os.path.join(dst, 'cells.json'), encoding='utf-8'))
    stand_h = next(c['h'] for c in cells if c['name'] == st['stand'])
    for code, row in R4.get(base, {}).items():
        sheet = os.path.join(SRC, f'sprite_{base}_sit_{code}.jpg')
        shutil.copy2(sheet, os.path.join(dst, 'src', code + '.jpg'))
        figs = cells_of(sheet, expect=len(row))
        med = sorted(f.height for f in figs)[len(figs) // 2]
        kk = SEATED * stand_h / med
        for spec, im in zip(row, figs):
            if spec is None:
                continue
            nm, b, face = spec
            im = im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS)
            im.save(os.path.join(dst, nm + '.png'))
            cells = [c for c in cells if c['name'] != nm] + [dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height))]
            st['poses'][nm] = nm
            st['faces'][nm] = face
            g = st['pose_bearings'].setdefault(nm[:2], [])
            g[:] = [r for r in g if r[1] != nm] + _signed([(b, nm)], st['faces'])
        print(f'c_{base}_sit: {code} -> {[r[0] for r in row if r]} at scale {kk:.3f}')
    note = {'nyc_gent': 'round 4: pc1-3 applauding seated at ~125 (apart / together / apart; step pc1 pc2 pc3 pc2)',
            'nyc_woman': 'round 4: pr2 reading at 180 (back); PP2_r4 offer / take came out ~125 again (dups of po1 / pt1, not cut); no hand point measured for pr2'}[base]
    st['walk_notes'] = [n for n in st.get('walk_notes', []) if not n.startswith('round 4')] + [note]
    json.dump(sorted(cells, key=lambda c: c['name']), open(os.path.join(dst, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(dst, 'set.json'), 'w'), indent=1)


def boater():
    """c_nyc_boater_sit: the BT_r4 seated boater man, a seated-only set (laid out like aud_variants' c_fh_gent_*)"""
    base, code, row = BOATER
    gent = os.path.join(OUT, f'c_{base}_sit')
    gst = json.load(open(os.path.join(gent, 'set.json'), encoding='utf-8'))
    gcells = json.load(open(os.path.join(gent, 'cells.json'), encoding='utf-8'))
    stand_h = next(c['h'] for c in gcells if c['name'] == gst['stand'])
    dst = os.path.join(OUT, 'c_nyc_boater_sit')
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(os.path.join(dst, 'src'))
    sheet = os.path.join(SRC, f'sprite_{base}_sit_{code}.jpg')
    shutil.copy2(sheet, os.path.join(dst, 'src', code + '.jpg'))
    figs = cells_of(sheet, expect=len(row))
    med = sorted(f.height for f in figs)[len(figs) // 2]
    kk = SEATED * stand_h / med
    cells, faces, pbs = [], {}, []
    for (nm, b, face), im in zip(row, figs):
        im = im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS)
        im.save(os.path.join(dst, nm + '.png'))
        cells.append(dict(name=nm, group='ps', w=im.width, h=im.height, ref=float(im.height)))
        faces[nm] = face
        pbs.append((b, nm))
    names = sorted(c['name'] for c in cells)
    st = dict(stand='ps1', widen={}, note=f'Ep 3 round 4 (ep3/tools/seated_addon.py): {code} of c_{base}_sit at {kk:.3f} '
              f'(seated {SEATED} x the gent\'s standing {stand_h}px); a seated-only set like c_fh_gent_*',
              poses={**{n: n for n in names}, 'seated': 'ps'}, faces=faces, facing=3, bearings=gst['bearings'],
              missing=gst['missing'], pose_bearings={'ps': _signed(pbs, faces)},
              walk_notes=['seated only: the Faneuil Hall man in a straw boater and cream linen suit, hands on knees, folding chair: ps1 ~120, ps2 90, ps3 180',
                          'no stands or walks (the standing gallery uses nyc_gent); no hand points measured yet'],
              stand_h=stand_h)
    json.dump(sorted(cells, key=lambda c: c['name']), open(os.path.join(dst, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(dst, 'set.json'), 'w'), indent=1)
    print(f'c_nyc_boater_sit: {[r[0] for r in row]} at scale {kk:.3f}')


if __name__ == '__main__':
    if sys.argv[1:2] == ['r4']:
        for b in R4:
            add_r4(b)
        boater()
    else:
        for b in sys.argv[1:] or ['nyc_gent', 'nyc_woman']:
            build(b)
