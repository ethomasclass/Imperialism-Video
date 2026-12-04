# Ep 3 ch67 round 2 (ch67_BUILDSPEC section 6): derived seated audience cells for Faneuil Hall, June 1898.
# Reads c_nyc_gent_sit / c_nyc_woman_sit (never edits them) and writes c_fh_gent_a.. / c_fh_woman_a.. with the same cell
# names, set.json (bearings, hand points, chair_x) and cells.json. Men: the top hat repainted as a straw boater, a bowler
# or a bare head (flat poster shapes, the sprites' outline weight); coats and trousers retinted. Women: a white
# shirtwaist (bodice and sleeves; gloves kept), a pale grey-blue dress; the hat recoloured to straw or given flowers.
#   python ep3/tools/aud_variants.py      -> the sets + tests/ep3_preview/sprite_test/c_fh_variants.jpg
import json, os, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
MEN_CELLS = ['ps1', 'ps2', 'ps3', 'pr1', 'po1', 'pt1', 'pr2', 'po2', 'pt2']
WOM_CELLS = ['ps1', 'ps2', 'ps3', 'pr1', 'po1', 'pt1']


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# hat, hair, coat, trousers, band
MEN = {
    'a': dict(hat='boater', coat='#8a8a84', trou='#3a3a3e', band='#1c2233'),
    'b': dict(hat='boater', coat='#252c3a', trou='#d8d0bc', band='#1a1a1a'),
    'c': dict(hat='boater', coat='#b9a888', trou='#d8d0bc', band='nrn'),
    'd': dict(hat='bare', hair='#4a3426', coat='#3a3a3e', trou=None),
    'e': dict(hat='bare', hair='#9a9894', coat='#4a3a2e', trou=None),
    'f': dict(hat='bowler', hcol='#1e1f22', coat=None, trou=None),
    'g': dict(hat='bowler', hcol='#4a3a2e', coat='#252c3a', trou='#3a3a3e'),
    'h': dict(hat='bare', hair='#e2ddd2', coat='#252c3a', trou=None),
    'j': dict(hat='bare', hair='#d2a888', bald=True, coat='#2b2b30', trou='#3a3a3e'),   # bald (the Senate)
    'i': dict(hat='top', coat='#4a3a2e', trou='#3a3a3e'),          # the B2 hero C: the drawn top hat (the repaints fail on the tilted PP hats)
}
WOMEN = {
    'a': dict(body='shirt', hat='straw'),
    'b': dict(body='shirt', hat=None),
    'c': dict(body='pale', hat='flowers'),
}


def lum(a):
    return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11


def head_geom(a):
    """the top hat: crown centre x, crown width, brim row (the widest dark row), from the bluish-black hat pixels"""
    L = lum(a)
    hatpx = (a[..., 3] > 100) & (L < 60) & (a[..., 2] >= a[..., 0] - 3)
    H = a.shape[0]
    rows = []
    for y in range(0, min(90, H)):
        xs = np.where(hatpx[y])[0]
        rows.append((xs.min(), xs.max()) if len(xs) else None)
    crown = [r for r in rows[12:40] if r]
    cx = float(np.median([(r[0] + r[1]) / 2 for r in crown]))
    w = float(np.median([r[1] - r[0] for r in crown]))
    widths = [(r[1] - r[0]) if r else 0 for r in rows]
    brim = int(np.argmax(widths[30:70]) + 30)
    return cx, w, brim, hatpx


def tint(a, mask, col, ref):
    L = lum(a)
    f = np.clip(L / ref, 0.35, 1.45)[..., None]
    out = a.copy()
    out[..., :3] = np.where(mask[..., None], np.clip(hexc(col) * f, 0, 255), a[..., :3])
    return out


def man(a, v):
    H, W = a.shape[:2]
    cx, w, brim, hatpx = head_geom(a)
    L = lum(a)
    yy = np.arange(H)[:, None] * np.ones((1, W))
    xx = np.ones((H, 1)) * np.arange(W)[None, :]
    out = a.copy()
    if v['hat'] != 'top':
        rm = (out[..., 3] > 0) & (L < 68) & (a[..., 2] >= a[..., 0] - 3) & (yy <= brim + 24) & (np.abs(xx - cx) < w * 1.5)
        out[rm] = 0
        out[(yy < brim - 5) & (np.abs(xx - cx) < w * 1.3)] = 0          # the crown's soft outline too
    # coat / trousers (below the head)
    body = (out[..., 3] > 100) & (yy > brim + 30) & (yy < H - 40)
    if v.get('coat'):
        cm = body & (L < 75) & (a[..., 2] >= a[..., 0] - 3)
        out = tint(out, cm, v['coat'], 24.0)
    if v.get('trou'):
        sat = a[..., :3].max(-1) - a[..., :3].min(-1)
        tm = body & (yy > H * 0.45) & (sat < 22) & (L > 70) & (L < 185)
        out = tint(out, tm, v['trou'], 125.0)
    if v['hat'] == 'top':
        return out
    # paint under: the hair dome, then the hat on top of the composite
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    hair = v.get('hair', '#4a3426')
    if v['hat'] in ('boater', 'bowler'):
        hair = '#4a3426'
    hw = w * 0.52
    d.ellipse((cx - hw, brim - w * 0.42, cx + hw, brim + w * 0.45), fill=tuple(int(c) for c in hexc(hair)) + (255,))
    im = Image.fromarray(out.astype(np.uint8), 'RGBA')
    if v['hat'] == 'bare' and v.get('hair') and not v.get('bald'):
        # recolour the drawn hair (reddish dark pixels near the head) to match the dome
        o2 = np.array(im).astype(float)
        hm = (o2[..., 3] > 100) & (yy > brim - 8) & (yy < brim + 45) & (np.abs(xx - cx) < w * 0.9) & \
             (o2[..., 0] > o2[..., 2] + 6) & (lum(o2) < 95) & ~((o2[..., 0] > 150) & (o2[..., 1] > 100))
        o2 = tint(o2, hm, v['hair'], 45.0)
        im = Image.fromarray(o2.astype(np.uint8), 'RGBA')
    base.alpha_composite(im)
    d = ImageDraw.Draw(base)
    ol = (40, 32, 24, 255)
    if v['hat'] == 'bare':
        # the top of the head over whatever is left of the brim: a dome clipped at the old brim line
        top = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dt = ImageDraw.Draw(top)
        hc = hexc(v.get('hair', '#4a3426'))
        dt.ellipse((cx - w * 0.47, brim - w * 0.36, cx + w * 0.47, brim + w * 0.55), fill=tuple(int(c) for c in hc) + (255,))
        dt.arc((cx - w * 0.47, brim - w * 0.36, cx + w * 0.47, brim + w * 0.55), 180, 360, fill=tuple(int(c * 0.6) for c in hc) + (255,), width=2)
        ta = np.array(top)
        ta[int(brim + 14):] = 0
        base.alpha_composite(Image.fromarray(ta, 'RGBA'))
    if v['hat'] == 'boater':
        straw, shade = hexc('#dcc48e'), hexc('#b99d66')
        cw, ch = w * 0.98, 30
        top = brim - 4 - ch
        d.rectangle((cx - cw / 2, top + 3, cx + cw / 2, brim - 3), fill=tuple(int(c) for c in straw) + (255,), outline=ol)
        d.rectangle((cx + cw * 0.12, top + 4, cx + cw / 2 - 1, brim - 4), fill=tuple(int(c) for c in shade) + (255,))
        d.ellipse((cx - cw / 2, top, cx + cw / 2, top + 7), fill=tuple(int(c) for c in straw * 1.04) + (255,), outline=ol)
        bands = {'nrn': ['#252c4a', '#a8302c', '#252c4a']}.get(v.get('band'), [v.get('band', '#1a1a1a')] * 3)
        for i, bc in enumerate(bands):
            y0 = brim - 13 + i * 3
            d.rectangle((cx - cw / 2 + 1, y0, cx + cw / 2 - 1, y0 + 3), fill=tuple(int(c) for c in hexc(bc)) + (255,))
        bw = w * 1.62
        d.ellipse((cx - bw / 2, brim - 6, cx + bw / 2, brim + 3), fill=tuple(int(c) for c in straw) + (255,), outline=ol)
        d.ellipse((cx - bw / 2 + 3, brim - 1, cx + bw / 2 - 3, brim + 2), fill=tuple(int(c) for c in shade) + (255,))
    elif v['hat'] == 'bowler':
        hc = hexc(v['hcol'])
        cw = w * 1.02
        d.ellipse((cx - cw / 2, brim - cw * 0.72, cx + cw / 2, brim + cw * 0.3), fill=tuple(int(c) for c in hc) + (255,), outline=ol)
        d.ellipse((cx - cw * 0.3, brim - cw * 0.62, cx - cw * 0.05, brim - cw * 0.35), fill=tuple(int(min(255, c * 1.5 + 18)) for c in hc) + (255,))
        d.rectangle((cx - cw / 2 + 1, brim - 9, cx + cw / 2 - 1, brim - 3), fill=tuple(int(c * 0.6) for c in hc) + (255,))
        bw = w * 1.36
        d.ellipse((cx - bw / 2, brim - 6, cx + bw / 2, brim + 2), fill=tuple(int(c) for c in hc) + (255,), outline=ol)
    return np.array(base).astype(float)


def woman(a, v):
    H, W = a.shape[:2]
    L = lum(a)
    yy = np.arange(H)[:, None] * np.ones((1, W))
    out = a.copy()
    dress = (a[..., 3] > 100) & (L < 95) & (a[..., 2] >= a[..., 0] - 2) & (yy > 95)
    if v['body'] == 'shirt':
        m = dress & (yy < 262)
        out = tint(out, m, '#e6e0d2', 52.0)
    elif v['body'] == 'pale':
        out = tint(out, dress & (yy < H - 30), '#9aa6b4', 52.0)
    hat = (a[..., 3] > 100) & (yy < 62) & (L < 80) & (a[..., 2] >= a[..., 0] - 4)
    if v['hat'] == 'straw':
        out = tint(out, hat, '#d4bc86', 50.0)
    elif v['hat'] == 'flowers':
        ys, xs = np.where(hat & (yy > 20))
        if len(xs):
            im = Image.fromarray(out.astype(np.uint8), 'RGBA')
            d = ImageDraw.Draw(im)
            cx, y0 = xs.mean(), ys.min()
            for i, (dx, col) in enumerate(((-14, '#c8606a'), (-4, '#f0e6d0'), (7, '#c8606a'))):
                c = tuple(int(c_) for c_ in hexc(col)) + (255,)
                d.ellipse((cx + dx - 5, y0 + 2 + (i % 2) * 3, cx + dx + 5, y0 + 11 + (i % 2) * 3), fill=c, outline=(60, 40, 40, 255))
            out = np.array(im).astype(float)
    return out


def make(src, dst, cells, fn, v):
    sd, dd = os.path.join(SPR, 'c_' + src), os.path.join(SPR, 'c_' + dst)
    os.makedirs(dd, exist_ok=True)
    st = json.load(open(os.path.join(sd, 'set.json'), encoding='utf-8'))
    cj = json.load(open(os.path.join(sd, 'cells.json'), encoding='utf-8'))
    for c in cells:
        a = np.array(Image.open(os.path.join(sd, c + '.png')).convert('RGBA')).astype(float)
        Image.fromarray(np.clip(fn(a, v), 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(dd, c + '.png'))
    st['note'] = f'derived from c_{src} by ep3/tools/aud_variants.py: {v}'
    st['stand_h'] = st.get('stand_h') or next(c['h'] for c in cj if c['name'] == st['stand'])
    st['stand'] = cells[0]
    st['poses'] = {c: c for c in cells}
    st['poses']['seated'] = 'ps'
    st.pop('turn', None)
    st['pose_bearings'] = {k: [r for r in tab if r[1] in cells] for k, tab in st['pose_bearings'].items()}
    st['faces'] = {k: f for k, f in st['faces'].items() if k in cells}
    for k in ('walk', 'walk_side', 'walk_away', 'stand_cells'):
        st.pop(k, None)
    json.dump(st, open(os.path.join(dd, 'set.json'), 'w', encoding='utf-8'), indent=1)
    json.dump([c for c in cj if c['name'] in cells], open(os.path.join(dd, 'cells.json'), 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    tiles = []
    for k, v in MEN.items():
        make('nyc_gent_sit', f'fh_gent_{k}', MEN_CELLS, man, v)
        tiles.append((f'fh_gent_{k} {v["hat"]}', f'fh_gent_{k}'))
    for k, v in WOMEN.items():
        make('nyc_woman_sit', f'fh_woman_{k}', WOM_CELLS, woman, v)
        tiles.append((f'fh_woman_{k} {v["body"]}/{v["hat"]}', f'fh_woman_{k}'))
    # the sheet: every variant ps1 / ps3 (and the B2 hero cells) at 300 px tall
    row = []
    for lab, s in [('orig gent', 'nyc_gent_sit'), ('orig woman', 'nyc_woman_sit')] + tiles:
        for c in ('ps1', 'ps3', 'po1'):
            p = os.path.join(SPR, 'c_' + s, c + '.png')
            im = Image.open(p).convert('RGBA')
            im = im.resize((int(im.size[0] * 300 / im.size[1]), 300), Image.LANCZOS)
            bg = Image.new('RGBA', (im.size[0], 330), (120, 110, 96, 255))
            bg.alpha_composite(im, (0, 0))
            ImageDraw.Draw(bg).text((3, 312), f'{lab} {c}', fill=(255, 255, 255, 255))
            row.append(bg.convert('RGB'))
    per = 9
    lines = [row[i:i + per] for i in range(0, len(row), per)]
    Wt = max(sum(t.size[0] + 6 for t in ln) for ln in lines)
    sheet = Image.new('RGB', (Wt, 336 * len(lines)), (60, 60, 60))
    for j, ln in enumerate(lines):
        x = 0
        for t in ln:
            sheet.paste(t, (x, j * 336))
            x += t.size[0] + 6
    sheet.save(os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test', 'c_fh_variants.jpg'), quality=90)
    print('variants', len(tiles))
