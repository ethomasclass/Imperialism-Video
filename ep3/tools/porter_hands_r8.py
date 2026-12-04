# Ep 3 sprite round 8 (Dec 3): the porter's empty-handed basket-handoff cells, c_porter98_m ph1-ph3, from
# sprite_porter_H1_r8.jpg (flat green, 3 figures facing image-right, near profile ~80): ph1 RECEIVE (leaning forward,
# hands at hip / knee height), ph2 CARRY (hands at the chest), ph3 PASS UP (arms raised over and in front of the head).
# The hands are empty and shaped round a basket rim: the 3D basket (ch45.basket) sits in them.
#
#   python ep3/tools/porter_hands_r8.py cut      cut the sheet into ph1-3 and ADD them to cells.json / set.json (the
#                                                old cells and their entries are not touched; a byte check is printed)
#   python ep3/tools/porter_hands_r8.py hands    write the drawn hand points into set.json and the proof sheet
#
# Why not cut_cards_ep3.py cut porter98_m: a full re-cut rewrites every cell and set.json and deletes the leg_guide
# kits it doesn't make (ea5-7, wa4-6). This script repeats the cutter's own steps for the one sheet: cells_of (key,
# line strip, edges, figure split), despill, one sheet scale, plus a fringe fix (the key left yellow-green anti-aliased
# fingertips that despill doesn't catch: hue > 47 deg within 5 px of the edge is turned to the skin's 36 deg), and
# (r3) a 1 px choke at the cut size with the edge recoloured from the nearest solid pixel (choke()).
# The spec entry (cards_spec_ep3.py 'H1_r8', '_bodyh' 618 = x1.1003) gives a future full re-cut the same scale.
#
# Scale: no figure stands upright and none holds a basket, so the sheet is scaled to match the pc cells (the same
# near-profile view, the same sheet family, k 1): at x1.10 the CARRY figure's belt, tunic hem, head cloth and head
# height land within ~1-2 % of pc2's (proof tests/ep3_preview/sprite_test/porter_r8_scale.jpg).
#
# set.json gets (cell px, x right, y down, at the cut size):
#   hand    {cell: [[x, y] near hand grip, [x, y] far hand grip]}   (as leaflet_hands.py)
#   rim     {cell: [x, y]}  where the basket's rim centre sits when this cell holds it: ph1 / ph2 the grips' midpoint
#                           (the fingers curl over the rim); ph3 at the raised hands too (they hold the rim from
#                           below: 1.58 m over the sole, one stage (0.85) over ph1's 0.73)
#   foot_x  {cell: x}       the soles' centre, the anchor that keeps one porter's cells on one spot
import json, os, sys, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import cut_cards_ep3 as C  # noqa: E402

SHEET = 'C:/15minhistorystyle/projects/American_Imperialism/ep3/flow/in/sprites/sprite_porter_H1_r8.jpg'
D = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_porter98_m')
PROOF = os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test')
NAMES = ['ph1', 'ph2', 'ph3']
SCALE = 680 / 618.0
BEARING = 80
# measured on the cut cells at 3x (proof sheet porter_r8_hands.png): near hand, far hand
HANDS = {'ph1': [[247, 337], [291, 318]],
         'ph2': [[163, 160], [238, 156]],
         'ph3': [[212, 44], [244, 37]]}
RIM = {'ph1': [269, 322], 'ph2': [200, 150], 'ph3': [228, 38]}


def fringe(im, hmin=47, edge=5):
    a = np.array(im.convert('RGBA'))
    hsv = np.array(Image.fromarray(a[..., :3]).convert('HSV')).astype(float)
    h = hsv[..., 0] * 360 / 255
    s = hsv[..., 1] / 255
    near = nd.binary_dilation(~(a[..., 3] > 200), iterations=edge)
    m = (a[..., 3] > 0) & near & (h > hmin) & (h < 170) & (s > 0.2)
    hsv[..., 0] = np.where(m, 36 * 255 / 360, hsv[..., 0])
    rgb = np.array(Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGB'))
    a[..., :3] = np.where(m[..., None], rgb, a[..., :3])
    return Image.fromarray(a, 'RGBA'), int(m.sum())


def choke(im):
    """(r3) the matte pulled in 1 px at the cut size and every edge pixel recoloured from the nearest solid one: the
    cutter keeps few-px-wide parts (fingers) un-eroded and firmed, so the keyed fingertips kept a light rim"""
    a = np.array(im.convert('RGBA')).astype(np.float32)
    al = nd.grey_erosion(a[..., 3], size=(3, 3))
    solid = al > 0.9 * 255
    inner = nd.binary_erosion(solid, iterations=4)              # (the thin fingers have no inside: they take the palm's)
    edge = nd.binary_dilation(~solid, iterations=3) & (al > 0)
    _, (iy, ix) = nd.distance_transform_edt(~inner, return_indices=True)
    rgb = np.where(edge[..., None], a[..., :3][iy, ix], a[..., :3])
    return Image.fromarray(np.dstack([rgb, al]).clip(0, 255).astype(np.uint8), 'RGBA')


def foot_x(path, rows=45):
    """the midpoint of the two feet (the centroids of the two biggest blobs in the bottom `rows` px)"""
    a = np.array(Image.open(path).convert('RGBA'))[..., 3] > 128
    sub = a[a.shape[0] - rows:]
    lab, n = nd.label(sub)
    if n == 0:
        return a.shape[1] / 2
    sz = nd.sum(sub, lab, range(1, n + 1))
    big = sorted(range(n), key=lambda i: -sz[i])[:2]
    big = [i for i in big if sz[i] > 0.25 * sz.max()]
    return round(float(np.mean([np.where(lab == i + 1)[1].mean() for i in big])), 1)


def digest():
    return {f: hashlib.md5(open(os.path.join(D, f), 'rb').read()).hexdigest() for f in sorted(os.listdir(D))
            if f.endswith('.png') and f[:2] != 'ph'}


def cut():
    before = digest()
    ims = C.cells_of(SHEET, expect=3)
    assert len(ims) == 3, len(ims)
    shutil.copy2(SHEET, os.path.join(D, 'src', 'H1_r8.jpg'))
    cells = [c for c in json.load(open(os.path.join(D, 'cells.json'), encoding='utf-8')) if c['name'] not in NAMES]
    st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
    for nm, im in zip(NAMES, ims):
        im = C.despill(im)
        im, n = fringe(im)
        im = im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS)
        im = fringe(C.despill(choke(im)), hmin=42, edge=12)[0]           # (r3) choke, then despill and the hue fix again
        im.save(os.path.join(D, nm + '.png'))
        cells.append(dict(name=nm, group='ph', w=im.width, h=im.height, ref=float(im.height)))
        st['poses'][nm] = nm
        st['faces'][nm] = 'right'
        st['cell_scale'][nm] = round(SCALE, 5)
        print(nm, im.size, 'fringe px', n)
    st['pose_bearings']['ph'] = sum(([[-BEARING, c, False], [BEARING, c, True]] for c in NAMES), [])
    st['scale_log']['H1_r8'] = round(SCALE, 3)
    note = 'round 8: ph RECEIVE / CARRY / PASS UP, empty hands round a basket rim (~80; H1_r8), for the 3D basket handoffs'
    if note not in st['walk_notes']:
        st['walk_notes'].append(note)
    json.dump(cells, open(os.path.join(D, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(D, 'set.json'), 'w', encoding='utf-8'), indent=1)
    after = digest()
    print('old cells byte-identical:', before == after, len(before), 'files')


def hands(write):
    st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
    fx = {c: foot_x(os.path.join(D, c + '.png')) for c in NAMES + ['pc1', 'pc2', 'pc3', 'pb1', 'pb2', 'pb3', 'pa3']}
    tiles = []
    for c in NAMES:
        im = Image.open(os.path.join(D, c + '.png')).convert('RGBA')
        bg = Image.new('RGBA', im.size, (150, 175, 150, 255))
        bg.alpha_composite(im)
        bg = bg.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        dr = ImageDraw.Draw(bg)
        for x, y in HANDS[c]:
            dr.ellipse((2 * x - 7, 2 * y - 7, 2 * x + 7, 2 * y + 7), outline=(255, 0, 0), width=3)
        x, y = RIM[c]
        dr.line((2 * x - 12, 2 * y, 2 * x + 12, 2 * y), fill=(0, 0, 255), width=3)
        dr.line((2 * x, 2 * y - 12, 2 * x, 2 * y + 12), fill=(0, 0, 255), width=3)
        dr.line((2 * fx[c], 2 * im.height - 40, 2 * fx[c], 2 * im.height), fill=(0, 0, 255), width=3)
        dr.text((6, 6), c, fill=(255, 255, 0))
        tiles.append(bg)
    W = sum(t.width + 8 for t in tiles)
    sh = Image.new('RGB', (W, max(t.height for t in tiles)), (0, 0, 0))
    x = 0
    for t in tiles:
        sh.paste(t, (x, 0))
        x += t.width + 8
    os.makedirs(PROOF, exist_ok=True)
    sh.save(os.path.join(PROOF, 'porter_r8_hands.png'))
    # the scale check: the cut cells beside pc2 / pc3 / s035 on one baseline, 20 px rules
    ims = [Image.open(os.path.join(D, c + '.png')).convert('RGBA') for c in NAMES + ['pc2', 'pc3', 'pb2', 's035']]
    W = sum(i.width + 10 for i in ims)
    H = max(i.height for i in ims)
    o = Image.new('RGBA', (W, H), (150, 175, 150, 255))
    x = 0
    for i in ims:
        o.alpha_composite(i, (x, H - i.height))
        x += i.width + 10
    dr = ImageDraw.Draw(o)
    for y in range(H, 0, -20):
        dr.line((0, y, W, y), fill=(255, 255, 255, 60) if (H - y) % 100 else (255, 0, 0, 160))
    o.convert('RGB').save(os.path.join(PROOF, 'porter_r8_scale.jpg'))
    print('foot_x', fx)
    if write:
        st['hand'] = HANDS
        st['rim'] = RIM
        st['foot_x'] = fx
        json.dump(st, open(os.path.join(D, 'set.json'), 'w', encoding='utf-8'), indent=1)
        print('wrote hand / rim / foot_x')


if __name__ == '__main__':
    if sys.argv[1:2] == ['cut']:
        cut()
    else:
        hands('--write' in sys.argv or sys.argv[1:2] == ['hands'])
