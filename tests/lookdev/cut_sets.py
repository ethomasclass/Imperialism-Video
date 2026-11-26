# Cut every Flow v3 sprite sheet in assets/sprites/c_<name>/src/ (A1 A2 B1 B2 C1 C2 P1 P2 D1 D2, three sprites per
# 16:9 image on #00FF00) into card cells for render/cards_hook.py, and write each set's cells.json + set.json.
# Cell names follow the Queen's set: ta1-3/tb1-3 turnaround, wa/wb three-quarter walk, sa/sb side walk, pa/pb poses,
# da/db details. A sheet Flow drew with a fourth figure keeps the first three (left to right).
#   python tests/lookdev/cut_sets.py [name ...]
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, 'assets', 'sprites')
CODES = {'A1': 'ta', 'A2': 'tb', 'B1': 'wa', 'B2': 'wb', 'C1': 'sa', 'C2': 'sb', 'P1': 'pa', 'P2': 'pb', 'D1': 'da', 'D2': 'db',
         'E1': 'ea', 'F1': 'fa', 'G1': 'ga'}   # G1 front walk, straight toward camera   # E1 strict profile walk, F1 back walk (the card-first facing kit)
# the pose a character switches to when its 3D figure gestures (cards_hook: poses['gesture']), and named poses
GESTURE = {'businessman': 'pa1', 'admiral': 'pa3', 'preacher': 'pa1', 'scientist': 'pa2', 'lieutenant': 'pa2', 'guard': 'pa2'}
# profile-walk frames Flow drew off-angle (checked by eye on the contact sheet): skip them until redrawn
BAD_E = {'scientist': {'ea2'}, 'field_hw': {'ea2'}, 'marine': {'ea2'}}
SEATED = {'seaman': 'pa1', 'marine': 'pa2', 'lieutenant': 'pa1'}


def key(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip(1.0 - (green - 0.10) / 0.22, 0, 1)
    a[..., 1] = np.clip(g - np.clip(green, 0, 1) * 0.65, 0, 1)            # despill
    return a, alpha


def drop_lines(mask):
    """thin template lines Flow sometimes draws (ground lines, box outlines): long 1-4 px runs over open green"""
    m = mask.copy()
    h, w = m.shape
    rows = m.mean(1) > 0.35
    for y in np.where(rows)[0]:
        if m[max(0, y - 6), :].mean() < 0.2 and m[min(h - 1, y + 6), :].mean() < 0.2:
            m[y, :] = False
    cols = m.mean(0) > 0.35
    for x in np.where(cols)[0]:
        if m[:, max(0, x - 6)].mean() < 0.2 and m[:, min(w - 1, x + 6)].mean() < 0.2:
            m[:, x] = False
    return nd.binary_opening(m, iterations=1)


def figures(alpha, details=False):
    mask = drop_lines(alpha > 0.5)
    lab, n = nd.label(mask)
    if n == 0:
        return []
    sizes = nd.sum(mask, lab, range(1, n + 1))
    big = [i + 1 for i, s in enumerate(sizes) if s > sizes.max() * (0.08 if not details else 0.04)]
    objs = nd.find_objects(lab)
    boxes = {i: objs[i - 1] for i in big}
    # small pieces (a cane tip, smoke, a dropped hat) join the nearest big figure by horizontal overlap
    for i in range(1, n + 1):
        if i in boxes or sizes[i - 1] < 30:
            continue
        sl = objs[i - 1]
        cx = (sl[1].start + sl[1].stop) / 2
        j = min(boxes, key=lambda k: abs((boxes[k][1].start + boxes[k][1].stop) / 2 - cx))
        lab[lab == i] = j
    # merge figures whose columns overlap heavily (a figure split in two by the keyer)
    order = sorted(boxes, key=lambda k: boxes[k][1].start)
    merged = []
    for k in order:
        s = boxes[k]
        if merged:
            p = merged[-1]
            ov = min(p['x1'], s[1].stop) - max(p['x0'], s[1].start)
            if ov > 0.6 * min(p['x1'] - p['x0'], s[1].stop - s[1].start):
                p['ids'].append(k); p['x0'] = min(p['x0'], s[1].start); p['x1'] = max(p['x1'], s[1].stop)
                p['y0'] = min(p['y0'], s[0].start); p['y1'] = max(p['y1'], s[0].stop)
                continue
        merged.append(dict(ids=[k], x0=s[1].start, x1=s[1].stop, y0=s[0].start, y1=s[0].stop))
    return lab, merged[:3]


def cut_set(name):
    d = os.path.join(ROOT, f'c_{name}')
    src = os.path.join(d, 'src')
    cells = []
    have = set()
    for code, stem in CODES.items():
        f = next((os.path.join(src, c) for c in (f'{code}.jpg', f'{code}_four.jpg', f'{code}.png') if os.path.exists(os.path.join(src, c))), None)
        if not f:
            continue
        rgb, alpha = key(f)
        res = figures(alpha, details=code.startswith('D'))
        if not res:
            continue
        lab, figs = res
        for k, fg in enumerate(figs, 1):
            m = np.isin(lab, fg['ids'])
            m = nd.binary_dilation(m, iterations=2)
            a = np.where(m, alpha, 0)
            y0, y1, x0, x1 = fg['y0'], fg['y1'], fg['x0'], fg['x1']
            pad = 6
            y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
            y1, x1 = min(alpha.shape[0], y1 + pad), min(alpha.shape[1], x1 + pad)
            out = np.dstack([rgb[y0:y1, x0:x1], a[y0:y1, x0:x1]])
            im = Image.fromarray((out * 255).astype(np.uint8), 'RGBA')
            bb = im.getbbox()
            im = im.crop((bb[0], bb[1], bb[2], bb[3]))
            nm = f'{stem}{k}'
            im.save(os.path.join(d, nm + '.png'))
            cells.append(dict(name=nm, group=stem, w=im.width, h=im.height, ref=float(im.height)))
            have.add(nm)
        print(f'  {name} {code}: {len(figs)} figure(s)')
    json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
    turn = [[0, 'ta1', False]]
    if 'ta2' in have: turn += [[-45, 'ta2', False]]
    if 'ta3' in have: turn += [[-90, 'ta3', False], [90, 'ta3', True]]
    if 'tb3' in have: turn += [[45, 'tb3', False]]
    elif 'ta2' in have: turn += [[45, 'ta2', True]]
    if 'tb1' in have: turn += [[-135, 'tb1', False], [135, 'tb1', True]]
    if 'tb2' in have: turn += [[180, 'tb2', False]]
    walk = [c for c in ('wa1', 'wa2', 'wa3', 'wb1', 'wb2', 'wb3') if c in have] or ['ta2' if 'ta2' in have else 'ta1']
    side = [c for c in ('sa1', 'sa2', 'sa3', 'sb1', 'sb2', 'sb3') if c in have]
    poses = {c: c for c in ('pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3') if c in have}
    if name in GESTURE and GESTURE[name] in have:
        poses['gesture'] = GESTURE[name]
    if name in SEATED and SEATED[name] in have:
        poses['seated'] = SEATED[name]
    st = dict(stand='ta1', turn=turn, walk=walk, poses=poses, widen={},
              note='Flow v3 sheets cut by tests/lookdev/cut_sets.py')
    if side:
        st['walk_side'] = side
    # the facing kit supersedes the v3 side walk (Flow drew those frames at mixed angles, so the head flickered
    # between profile and three-quarter): contact, passing, contact, passing
    good = [c for c in ('ea1', 'ea2', 'ea3') if c in have and c not in BAD_E.get(name, ())]
    if len(good) == 3:
        st['walk_side'] = ['ea1', 'ea2', 'ea3', 'ea2']
        st['turn'] = [t for t in turn if abs(t[0]) != 90] + [[-90, 'ea2', False], [90, 'ea2', True]]
    elif len(good) == 2:
        st['walk_side'] = good
    if all(c in have for c in ('fa1', 'fa2', 'fa3')):
        st['walk_away'] = ['fa1', 'fa2', 'fa3', 'fa2']
    if all(c in have for c in ('ga1', 'ga2', 'ga3')):
        st['walk_toward'] = ['ga1', 'ga2', 'ga3', 'ga2']
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    return len(cells)


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(n[2:] for n in os.listdir(ROOT) if n.startswith('c_') and os.path.isdir(os.path.join(ROOT, n, 'src')))
    for n in names:
        print(n, cut_set(n), 'cells', flush=True)
