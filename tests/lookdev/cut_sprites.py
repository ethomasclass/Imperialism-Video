# Keys the green screen off Flow sprite sheets and cuts them into one PNG per sprite, by connected shapes (so figures
# whose skirts overlap a neighbour's column still separate), or by a fixed grid for sheets of close-up details.
#   blender -b --python cut_sprites.py -- <out_dir> "<name>=<image>|<mode>[|<ref cells>]" ...
#   mode: cc (connected shapes, ordered row by row) or grid3x2 / grid6x1.  Writes <name><n>.png and cells.json.
import bpy, numpy as np, os, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
os.makedirs(OUT, exist_ok=True)
cells = []


def load(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip(1.0 - (green - 0.08) / 0.25, 0.0, 1.0)
    px[..., 1] = np.clip(g - np.clip(green, 0, 1) * 0.6, 0, 1)          # despill
    px[..., 3] = alpha
    return px, w, h


def drop_guides(px, mask):
    """template lines the generator drew in: long thin rows or columns of ink. Cleared where they run over open green."""
    h, w = mask.shape
    for y in np.where(mask.mean(axis=1) > 0.6)[0]:
        up = mask[max(0, y - 8)]
        kill = mask[y] & ~up
        px[y, kill, 3] = 0
    for x in np.where(mask.mean(axis=0) > 0.6)[0]:
        left = mask[:, max(0, x - 8)]
        kill = mask[:, x] & ~left
        px[kill, x, 3] = 0
    return px[..., 3] > 0.5


def components(mask):
    """connected shapes by row runs and union-find; returns a label image and a list of (label, area, x0, y0, x1, y1)"""
    h, w = mask.shape
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    runs_prev, all_runs = [], []
    for y in range(h):
        row = mask[y]
        d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
        runs = []
        j = 0
        for s, e in zip(starts, ends):
            lab = len(parent)
            parent.append(lab)
            while j < len(runs_prev) and runs_prev[j][1] <= s:
                j += 1
            k = j
            while k < len(runs_prev) and runs_prev[k][0] < e:
                a, b_ = find(lab), find(runs_prev[k][2])
                if a != b_:
                    parent[max(a, b_)] = min(a, b_)
                k += 1
            runs.append((s, e, lab))
            all_runs.append((y, s, e, lab))
        runs_prev = runs
    lab_img = np.zeros((h, w), dtype=np.int32)
    stats = {}
    for y, s, e, lab in all_runs:
        r = find(lab)
        lab_img[y, s:e] = r
        st = stats.setdefault(r, [0, s, y, e, y])
        st[0] += e - s
        st[1], st[2], st[3], st[4] = min(st[1], s), min(st[2], y), max(st[3], e), max(st[4], y)
    return lab_img, [(k, *v) for k, v in stats.items()]


def save(name, crop):
    out = bpy.data.images.new(name, crop.shape[1], crop.shape[0], alpha=True)
    out.pixels = crop[::-1].astype(np.float32).ravel().tolist()
    out.filepath_raw = os.path.join(OUT, name + '.png')
    out.file_format = 'PNG'
    out.save()


for spec in argv[1:]:
    name, rest = spec.split('=', 1)
    bits = rest.split('|')
    path, mode, refs = bits[0], bits[1], (bits[2] if len(bits) > 2 else '')
    px, w, h = load(path)
    mask = px[..., 3] > 0.5
    got = []
    if mode == 'cc':
        mask = drop_guides(px, mask)
        lab, stats = components(mask)
        big = [s for s in stats if s[1] > 0.004 * w * h]
        for s in stats:                                      # small shapes (a lace point, a pen) join the big shape whose box holds them
            if s in big:
                continue
            cx, cy = (s[2] + s[4]) / 2, (s[3] + s[5]) / 2
            host = next((b for b in big if b[2] <= cx <= b[4] and b[3] <= cy <= b[5]), None)
            if host is not None and s[1] > 12:
                lab[lab == s[0]] = host[0]
        rows = sorted(big, key=lambda b: (b[3] + b[5]) / 2)
        bands, cur = [], [rows[0]]
        for b in rows[1:]:
            if (b[3] + b[5]) / 2 - (cur[-1][3] + cur[-1][5]) / 2 > 0.25 * h:
                bands.append(cur)
                cur = [b]
            else:
                cur.append(b)
        bands.append(cur)
        for band in bands:
            for b in sorted(band, key=lambda b: (b[2] + b[4]) / 2):
                ys, xs = np.where(lab == b[0])
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                crop = px[y0:y1, x0:x1].copy()
                crop[..., 3] *= (lab[y0:y1, x0:x1] == b[0])
                got.append(crop)
    elif mode.startswith('cols'):                            # hand-placed column cuts, for a strip whose sprites touch: cols=268,487,...
        xs_cut = [0] + [int(v) for v in mode.split('=')[1].split(',')] + [w]
        for a, b_ in zip(xs_cut, xs_cut[1:]):
            sub = px[:, a:b_]
            m = sub[..., 3] > 0.5
            ys, xs = np.where(m)
            got.append(sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy())
    else:
        nx, ny = (3, 2) if mode == 'grid3x2' else (6, 1)
        for j in range(ny):
            for i in range(nx):
                sub = px[j * h // ny + 3:(j + 1) * h // ny - 3, i * w // nx + 3:(i + 1) * w // nx - 3]
                m = sub[..., 3] > 0.5
                ys, xs = np.where(m)
                got.append(sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy())
    hs = [c.shape[0] for c in got]
    ref_idx = [int(k) - 1 for k in refs.split(',')] if refs else list(range(len(got)))
    ref = float(np.median([hs[k] for k in ref_idx if k < len(hs)]))
    for k, crop in enumerate(got):
        nm = f'{name}{k + 1}'
        save(nm, crop)
        cells.append(dict(name=nm, group=name, w=int(crop.shape[1]), h=int(crop.shape[0]), ref=ref))
    print('CUT', name, mode, [(c.shape[1], c.shape[0]) for c in got], 'ref', ref, flush=True)
json.dump(cells, open(os.path.join(OUT, 'cells.json'), 'w'), indent=1)
