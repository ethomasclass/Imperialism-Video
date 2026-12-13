"""SET 2 / SET 3 sprite data, run after cut_cards_ep4.py cut ep4_cuban_crowd ep4_flagparty_u ep4_flagparty_c ep4_colombian_soldier:
  * set.json 'anchor' (head-and-torso centroid) and 'body_px' {cell: head top to feet in px} (raised arms are above the
    head, so the bounding box is not the body height);
  * flag parties: the drawn rope is erased; 'fist' {cell: [[x, y] upper, [x, y] lower]} (px, y down);
  * the crowd's arm-down cells <cell>_d (hat-wavers and wavers before the cheer): the body half with the lowered arm is
    mirrored over the raised one;
  * crowd recolours _v1 .. _v3 (garments only) and soldier recolours _v1 .. _v3 as sets of their own.
  python ep4/tools/set23_anchors.py"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')


def load(s, c):
    return np.array(Image.open(os.path.join(SPR, s, c + '.png')).convert('RGBA'))


def save(s, c, a):
    Image.fromarray(a.astype(np.uint8)).save(os.path.join(SPR, s, c + '.png'))


def torso_x(al):
    h = al.shape[0]
    f = np.nonzero(al[int(h * .55):int(h * .62)])[1]          # hips
    return float(f.mean())


def head_top(al, x):
    w = max(10, int(al.shape[0] * .03))
    band = al[:, max(0, int(x) - w):int(x) + w]
    return int(np.nonzero(band.any(1))[0][0])


def runs(row):
    d = np.diff(np.concatenate(([0], row.astype(int), [0])))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def erase_rope(s, c):
    a = load(s, c)
    al = a[..., 3] > 100
    h, w = al.shape
    tx = torso_x(al)
    thin = {}
    for y in range(h):
        for x0, x1 in runs(al[y]):
            if x1 - x0 <= 13 and x0 > tx + 25:
                thin[y] = (x0, x1)
    xs = np.array([sum(v) / 2 for v in thin.values()])
    rx = float(np.median(xs))
    rows = sorted(y for y, v in thin.items() if abs(sum(v) / 2 - rx) < 45)
    for y in rows:
        x0, x1 = thin[y]
        a[y, max(0, x0 - 2):x1 + 2, 3] = 0
    # what is left near the rope line = the fists
    al = a[..., 3] > 100
    band = al[:, int(rx) - 5:int(rx) + 6].sum(1) >= 6
    ys = [r for r in runs(band) if r[1] - r[0] > 14]
    ys = [r for r in ys if r[1] < h * .7][:2]
    f = [[rx, (r[0] + r[1]) / 2] for r in ys]
    save(s, c, a)
    return f


def crop(a):
    from scipy import ndimage as nd
    lab, n = nd.label(a[..., 3] > 60)
    if n > 1:
        k = np.bincount(lab.ravel())[1:]
        big = nd.binary_dilation(lab == 1 + int(k.argmax()), iterations=3)
        a = a.copy()
        a[..., 3][~big] = 0
    ys, xs = np.nonzero(a[..., 3] > 8)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def arm_down(s, c, raised, hem=.47):
    """raised = +1 the raised arm is on the image right, -1 left. The other half is mirrored over it below the chin."""
    a = load(s, c)
    h, w = a.shape[:2]
    al = a[..., 3] > 100
    x = torso_x(al)
    tp = head_top(al, x)
    bh = h - tp
    neck = tp + int(bh * .155)                                 # just under the chin
    cx = int(round(np.nonzero(al[neck:neck + 8, int(x) - 40:int(x) + 40])[1].mean() + int(x) - 40))
    out = np.zeros((h, w + 400, 4), a.dtype)
    out[:, 200:200 + w] = a
    X = cx + 200
    hw = int(bh * .075)
    side = slice(X, None) if raised > 0 else slice(0, X + 1)
    top = out[:neck].copy()
    if raised > 0:
        top[:, X + hw:] = 0
    else:
        top[:, :X - hw] = 0
    out[:neck] = top
    y1 = tp + int(bh * .60)
    n = 190 + 0
    for y in range(neck, y1):
        src = (out[y, X - n:X + 1][::-1] if raised > 0 else out[y, X:X + n + 1][::-1]).copy()     # image order
        if y < tp + int(bh * hem):                             # shirt or jacket: the whole half is mirrored
            if raised > 0:
                out[y, X:] = 0
                out[y, X:X + n + 1] = src
            else:
                out[y, :X + 1] = 0
                out[y, X - n:X + 1] = src
        else:                                                   # below the hem: only the hand, laid beside his own leg
            rr = runs(src[:, 3] > 100)
            if not rr:
                continue
            x0, x1 = rr[-1] if raised > 0 else rr[0]
            w0 = int(bh * .062)
            x0, x1 = (max(x0, x1 - w0), x1) if raised > 0 else (x0, min(x1, x0 + w0))
            o = X if raised > 0 else X - n
            seg = src[x0:x1]
            dst = out[y, o + x0:o + x1]
            free = dst[:, 3] < 100
            if len(rr) > 1:
                free[:] = True
            dst[free] = seg[free]
    out = crop(out)
    save(s, c + '_d', out)
    return out.shape


def relayer(s, dst, jobs):
    """copy a set with garment recolours: jobs {cell: [(ref rgb, tolerance, new rgb)]}: pixels whose chroma direction is
    near ref's take new's colour at their own relative value"""
    d0, d1 = os.path.join(SPR, s), os.path.join(SPR, dst)
    os.makedirs(d1, exist_ok=True)
    for f in os.listdir(d0):
        if f.endswith(('.png', '.json')):
            shutil.copy(os.path.join(d0, f), d1)
    for c, js in jobs.items():
        if not os.path.exists(os.path.join(d0, c + '.png')):
            continue
        a = load(s, c).astype(float)
        rgb = a[..., :3].copy()
        done = np.zeros(rgb.shape[:2], bool)
        for ref, tol, new in js:
            ref, new = np.array(ref, float), np.array(new, float)
            L = rgb.mean(2) + 1e-3
            k = L / ref.mean()
            dist = np.abs(rgb / L[..., None] - ref / ref.mean()).sum(2)
            m = (dist < tol) & (k > .45) & (k < 1.5) & ~done
            a[..., :3][m] = np.clip(new * k[m][:, None], 0, 255)
            done |= m
        save(dst, c, a)


def data(s):
    d = os.path.join(SPR, s)
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    st['anchor'], st['body_px'] = {}, {}
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'):
            c = f[:-4]
            al = load(s, c)[..., 3] > 128
            h = al.shape[0]
            x = torso_x(al)
            t = head_top(al, x) if not c.startswith('ea') else 0
            st['anchor'][c] = round(x, 1)
            st['body_px'][c] = h - t
    return d, st


if __name__ == '__main__':
    cr = 'c_ep4_cuban_crowd'
    for c, r in (('pa1', 1), ('pa3', 1), ('pb1', -1), ('pc1', 1), ('pc3', 1), ('pd1', 1)):
        print('arm down', c, arm_down(cr, c, r))
    d, st = data(cr)
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(cr, st['body_px'])
    V = {'v1': dict(shirt=(150, 178, 196), tr=(112, 92, 72), dr2=(168, 98, 86), dr3=(188, 204, 190), suit=(206, 190, 158), dr4=(236, 202, 192),
                    shawl=(160, 72, 62), suit5=(122, 102, 82), dr6=(112, 136, 98), tr7=(92, 100, 120), skirt=(122, 62, 60)),
         'v2': dict(shirt=(226, 190, 140), tr=(78, 92, 112), dr2=(108, 128, 148), dr3=(232, 190, 180), suit=(176, 184, 186), dr4=(236, 226, 176),
                    shawl=(86, 120, 116), suit5=(204, 192, 168), dr6=(176, 92, 74), tr7=(120, 92, 70), skirt=(86, 98, 130)),
         'v3': dict(shirt=(206, 150, 130), tr=(96, 100, 78), dr2=(196, 170, 110), dr3=(160, 178, 200), suit=(150, 138, 120), dr4=(190, 206, 172),
                    shawl=(196, 120, 90), suit5=(76, 92, 112), dr6=(150, 160, 186), tr7=(150, 140, 112), skirt=(134, 112, 78))}
    for v, q in V.items():
        j = {}
        for c in ('pa1', 'pa1_d'):
            j[c] = [((239, 232, 214), .13, q['shirt']), ((55, 66, 66), .22, q['tr'])]
        for c in ('pb1', 'pb1_d', 'pc1', 'pc1_d'):
            j[c] = [((87, 73, 62), .14, q['tr'])]
        for c in ('pa3', 'pa3_d', 'pc3', 'pc3_d'):
            j[c] = [((240, 234, 218), .13, q['suit'])]
        j['pa2'] = j['pc2'] = [((50, 54, 52), .2, q['skirt'])]
        j['pb2'] = [((154, 135, 119), .12, q['dr2'])]
        j['pb3'] = [((214, 199, 170), .12, q['dr3'])]
        j['pd1'] = j['pd1_d'] = [((190, 203, 214), .16, q['suit'])]
        j['pd2'] = [((193, 216, 222), .16, q['dr4'])]
        j['pd3'] = [((190, 145, 65), .3, q['shawl'])]
        j['pe1'] = [((85, 88, 92), .13, q['suit5'])]
        j['pe2'] = [((189, 140, 63), .3, q['dr6'])]
        j['pe3'] = [((125, 123, 115), .13, q['tr7'])]
        relayer(cr, cr + '_' + v, j)
    for s in ('c_ep4_flagparty_u', 'c_ep4_flagparty_c'):
        src = os.path.join(SPR, s, '_rope')
        if not os.path.isdir(src):
            os.makedirs(src)
            for c in ('pa1', 'pa2', 'pa3'):
                shutil.copy(os.path.join(SPR, s, c + '.png'), src)
        fist = {}
        for c in ('pa1', 'pa2', 'pa3'):
            shutil.copy(os.path.join(src, c + '.png'), os.path.join(SPR, s))
            fist[c] = erase_rope(s, c)
        if s.endswith('_u') and len(fist['pa1']) < 2:           # his two fists are 26 px apart sideways: the upper read by eye
            fist['pa1'].insert(0, [250.0, 106.0])
        d, st = data(s)
        st['fist'], st['stand'] = fist, 'pa2'
        for c in ('pa1', 'pa2', 'pa3'):                      # the puller's feet stay put: anchored on the shoes
            al = load(s, c)[..., 3] > 128
            st['anchor'][c] = round(float(np.nonzero(al[-28:])[1].mean()), 1)
        json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
        print(s, st['body_px'], fist)
    co = 'c_ep4_colombian_soldier'
    for c in ('pa1', 'pa2', 'pa3'):
        save(co, c, crop(load(co, c)))
    d, st = data(co)
    for c in ('pa1', 'pa2', 'pa3'):                          # seated: the drawing is as tall as a standing man
        st['body_px'][c] = round(st['body_px'][c] / .77)
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(co, st['body_px'], st.get('headfix'), st.get('cell_scale', {}).get('s000'))
    K = (196, 178, 134)                                        # the drill's lit tone
    for v, q in {'v1': (226, 216, 196), 'v2': (168, 164, 150), 'v3': (206, 176, 128)}.items():
        relayer(co, co + '_' + v, {f[:-4]: [(K, .16, q)] for f in os.listdir(os.path.join(SPR, co)) if f.endswith('.png')})
