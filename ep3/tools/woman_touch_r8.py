# Ep 3 sprite round 8 (Dec 3): the woman's true touch for the ch 15 opener, c_ph18_woman pt1 / pt2, from
# sprite_ph18_woman_T1_r8.jpg (flat green, 2 figures, 3/4 back facing image-right): pt1 right palm flat out at shoulder
# height, upright; pt2 both palms flat at shoulder height, leaning in, head bowed toward her hands.
#
#   python ep3/tools/woman_touch_r8.py cut     cut + ADD pt1 / pt2 to cells.json / set.json (old cells byte-checked)
#   python ep3/tools/woman_touch_r8.py palms   write the palm points into set.json + the proof sheet
#
# Same steps as porter_hands_r8.py (cells_of, despill, a fingertip hue fix, one sheet scale, a 1 px choke with the edge
# recoloured from the nearest solid pixel). Scale: pt1 stands upright, so the sheet is scaled to make its head-top-to-sole
# height the set's standing height (631 px, as every ph18_woman cell; pc3 is 629); pt2 takes the same sheet scale.
#
# set.json gets (cell px, x right, y down, at the cut size):
#   palm    {cell: [[x, y] near (right) palm centre, [x, y] far palm centre or None]}
#   palm_tip{cell: x}  the rightmost opaque column of the palms: the line that must sit ON the bronze
#   foot_x  {cell: x}  the soles' centre (the anchor that keeps her on one spot across pt1 > pt2)
import json, os, sys, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import cut_cards_ep3 as C  # noqa: E402
from porter_hands_r8 import fringe, choke, foot_x  # noqa: E402

SHEET = 'C:/15minhistorystyle/projects/American_Imperialism/ep3/flow/in/sprites/sprite_ph18_woman_T1_r8.jpg'
D = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ph18_woman')
PROOF = os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test')
NAMES = ['pt1', 'pt2']
STAND_H = 631.0
# palm centres, measured on the cut cells (proof woman_r8_palms.png; skin centroid of each hand above the wrist)
PALM = {'pt1': [[262, 82], None], 'pt2': [[259, 74], [195, 68]]}


def digest():
    return {f: hashlib.md5(open(os.path.join(D, f), 'rb').read()).hexdigest() for f in sorted(os.listdir(D))
            if f.endswith('.png') and f[:2] != 'pt'}


def bbox_h(im):
    a = np.array(im.convert('RGBA'))[..., 3] > 128
    ys = np.where(a.any(axis=1))[0]
    return ys[-1] - ys[0] + 1


def tipfix(im, top=0.26, hmin=36):
    """the key left pt2's near fingertips yellow-green deep inside the tips (beyond fringe()'s edge band): in the top of
    the cell, skin-ish pixels with a hue past `hmin` deg take the hand's median skin hue, saturation and a darker value"""
    a = np.array(im.convert('RGBA'))
    hsv = np.array(Image.fromarray(a[..., :3]).convert('HSV')).astype(float)
    h = hsv[..., 0] * 360 / 255
    H = a.shape[0]
    reg = np.zeros(h.shape, bool)
    reg[:int(H * top)] = True
    al = a[..., 3] > 0
    skin = reg & al & (h > 10) & (h < hmin) & (hsv[..., 1] > 80)
    bad = reg & al & (h >= hmin) & (h < 170) & (hsv[..., 1] > 40)
    if bad.sum() == 0 or skin.sum() == 0:
        return im, 0
    hsv[..., 0] = np.where(bad, np.median(hsv[..., 0][skin]), hsv[..., 0])
    hsv[..., 1] = np.where(bad, np.median(hsv[..., 1][skin]), hsv[..., 1])
    hsv[..., 2] = np.where(bad, np.minimum(hsv[..., 2], np.median(hsv[..., 2][skin]) * 1.02), hsv[..., 2])
    rgb = np.array(Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGB'))
    a[..., :3] = np.where(bad[..., None], rgb, a[..., :3])
    return Image.fromarray(a, 'RGBA'), int(bad.sum())


def cut():
    before = digest()
    ims = C.cells_of(SHEET, expect=2)
    assert len(ims) == 2, len(ims)
    shutil.copy2(SHEET, os.path.join(D, 'src', 'T1_r8.jpg'))
    scale = STAND_H / bbox_h(ims[0])
    cells = [c for c in json.load(open(os.path.join(D, 'cells.json'), encoding='utf-8')) if c['name'] not in NAMES]
    st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
    for nm, im in zip(NAMES, ims):
        im = C.despill(im)
        im, n = fringe(im)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        im = fringe(C.despill(choke(im)), edge=12)[0]
        im, nt = tipfix(im)
        print(nm, 'tip px recoloured', nt)
        im.save(os.path.join(D, nm + '.png'))
        cells.append(dict(name=nm, group='pt', w=im.width, h=im.height, ref=float(im.height)))
        st['poses'][nm] = nm
        st['faces'][nm] = 'back'
        print(nm, im.size, 'fringe px', n, 'bbox h', bbox_h(im))
    st['scale_log']['T1_r8'] = round(scale, 3)
    note = 'round 8: pt1 / pt2 palms flat on a bell (3/4 back R; T1_r8), the ch 15 touch (palm points in "palm")'
    if note not in st['walk_notes']:
        st['walk_notes'].append(note)
    json.dump(cells, open(os.path.join(D, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(D, 'set.json'), 'w', encoding='utf-8'), indent=1)
    print('scale', round(scale, 4), 'old cells byte-identical:', before == digest(), len(before), 'files')


def skin_blobs(path, ymax_frac=0.33):
    """the hands: skin-coloured blobs right of the body in the top third; returns [(cx, cy, xmax)] right to left"""
    from scipy import ndimage as nd
    a = np.array(Image.open(path).convert('RGBA')).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 128) & (r > g + 12) & (g > b) & (r > 90) & (r < 235)
    H = a.shape[0]
    skin[int(H * ymax_frac):] = False
    lab, n = nd.label(skin)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) > 120:
            out.append((float(xs.mean()), float(ys.mean()), int(xs.max()), len(xs)))
    return sorted(out, key=lambda t: -t[2])


def palms():
    st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
    st.setdefault('palm', {}); st.setdefault('palm_tip', {}); st.setdefault('foot_x', {})
    tiles = []
    for c in NAMES:
        p = os.path.join(D, c + '.png')
        bl = skin_blobs(p)
        im = Image.open(p).convert('RGBA')
        a = np.array(im)[..., 3] > 128
        # palm centres: the top part of each hand blob (fingers up, palm flat): take the blob's pixels in its top 60 %
        pts = [q for q in PALM[c] if q]
        tip = int(np.where(a[: int(im.height * 0.33)].any(axis=0))[0].max())
        st['palm'][c] = PALM[c]
        st['palm_tip'][c] = tip
        st['foot_x'][c] = foot_x(p)
        print(c, 'blobs', [(round(x), round(y), xm, n) for x, y, xm, n in bl[:4]], 'tip', tip, 'foot', st['foot_x'][c])
        bg = Image.new('RGBA', im.size, (150, 175, 150, 255))
        bg.alpha_composite(im)
        bg = bg.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        dr = ImageDraw.Draw(bg)
        for x, y in pts:
            dr.ellipse((2 * x - 7, 2 * y - 7, 2 * x + 7, 2 * y + 7), outline=(255, 0, 0), width=3)
        dr.line((2 * tip, 0, 2 * tip, 2 * im.height * 0.33), fill=(255, 0, 255), width=2)
        dr.line((2 * st['foot_x'][c], 2 * im.height - 40, 2 * st['foot_x'][c], 2 * im.height), fill=(0, 0, 255), width=3)
        tiles.append(bg)
    ref = Image.open(os.path.join(D, 'pc3.png')).convert('RGBA')
    rb = Image.new('RGBA', ref.size, (150, 175, 150, 255)); rb.alpha_composite(ref)
    tiles.append(rb.resize((ref.width * 2, ref.height * 2), Image.LANCZOS))
    H = max(t.height for t in tiles)
    sh = Image.new('RGB', (sum(t.width + 8 for t in tiles), H), (0, 0, 0))
    x = 0
    for t in tiles:
        sh.paste(t, (x, H - t.height)); x += t.width + 8
    dr = ImageDraw.Draw(sh)
    for y in range(H, 0, -80):
        dr.line((0, y - 1, sh.width, y - 1), fill=(60, 60, 60))
    os.makedirs(PROOF, exist_ok=True)
    sh.save(os.path.join(PROOF, 'woman_r8_palms.png'))
    json.dump(st, open(os.path.join(D, 'set.json'), 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    {'cut': cut, 'palms': palms}[sys.argv[1]]()
