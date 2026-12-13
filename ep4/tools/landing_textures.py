"""Cloud and smoke cards for SETs 7, 8 and 10 (cel-shaded, the Ep 3 cumulus look): R = tone (0 belly, 0.5 body, 1 lit),
alpha = the shape. The colours come from each shot's light script in the shader (landing_kit.cloud_mat).
  python ep4/tools/landing_textures.py  -> ep4/blender/assets/landing/*.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'assets', 'landing'))
SS = 2


def cumulus(name, seed, W=1600, H=720, humps=5, tall=0.8, light=(-0.35, -0.5), flat=0.86):
    """a cloud bank: rows of puffs, back (tall) to front (low); each puff is body tone with a lit cap toward the light;
    a wavy shaded belly over a flat base"""
    r = random.Random(seed)
    w, h = W * SS, H * SS
    tone = Image.new('L', (w, h), 0)
    al = Image.new('L', (w, h), 0)
    dt, da = ImageDraw.Draw(tone), ImageDraw.Draw(al)
    base = h * flat
    peaks = [(0.16 + 0.68 * (i + r.uniform(0.2, 0.8)) / humps, tall * r.uniform(0.6, 1.0)) for i in range(humps)]

    def prof(u):
        v = 0.0
        for c, t in peaks:
            v = max(v, t * math.exp(-((u - c) / (0.10 + 0.05 * t)) ** 2))
        e = min(1.0, max(0.0, (u - 0.03) / 0.16), max(0.0, (0.97 - u) / 0.16))      # the bank runs out at both ends
        return (0.16 + v) * e * e * (3 - 2 * e)
    puffs = []
    for row, k in enumerate((1.0, 0.70, 0.42)):
        n = 9 + 4 * row
        for i in range(n):
            u = 0.07 + 0.86 * (i + r.uniform(0.1, 0.9)) / n
            top = prof(u) * (base - h * 0.05) * k
            rad = min(w * r.uniform(0.030, 0.066) * (1.12 - 0.12 * row), top * 0.75 + w * 0.006)
            puffs.append((row, u * w, base - top + rad * 0.8, rad))
    def blob(x, y, rx, ry, body):
        da.ellipse((x - rx, y - ry, x + rx, y + ry), fill=255)
        dt.ellipse((x - rx, y - ry, x + rx, y + ry), fill=body)
        a = 0.91
        ox, oy = light[0] * ry * 0.24, light[1] * ry * 0.26
        dt.ellipse((x + ox - rx * a, y + oy - ry * a, x + ox + rx * a, y + oy + ry * a), fill=255)
    for row, x, y, rad in puffs:                                     # each tower swells on its way down, in lumps
        body = (140, 175, 195)[row]
        lumps, yy, k = [], y, 0
        while yy < base + rad:
            sp = rad * 0.42 * k ** 0.8
            for s_ in ((0,) if k == 0 else (-1, 1) if k < 3 else (-1, 0, 1)):
                q = rad * r.uniform(0.78, 1.05) if k else rad
                lumps.append((k, x + s_ * sp + r.gauss(0, rad * 0.08), yy + (r.uniform(-0.1, 0.25) * rad if k else 0), q * 1.14, q))
            yy += rad * 0.62
            k += 1
        for k, *b in sorted(lumps, key=lambda b: b[2]):
            if 0.03 * w < b[0] - b[2] and b[0] + b[2] < 0.97 * w:
                blob(*b, body if k == 0 or r.random() < 0.10 or abs(b[0] - w / 2) > 0.36 * w else 250)
    tone = tone.filter(ImageFilter.GaussianBlur(SS * 1.2))
    a = np.asarray(al).copy()
    t = np.asarray(tone).copy()
    # the belly: everything under a wavy line goes to the shade tone, with a mid step above it
    for x in range(w):
        u = x / w
        wave = 0.075 + 0.014 * math.sin(u * 17 + seed) + 0.010 * math.sin(u * 43 + 2 * seed) + 0.03 * prof(u)
        y0 = int(base - h * wave)
        y1 = int(base - h * wave * 1.9)
        t[y0:, x] = 0
        seg = t[y1:y0, x]
        seg[seg > 150] = 150
    for x in range(w):
        u = x / w
        a[int(base - h * (0.012 + 0.012 * math.sin(u * 31 + seed) + 0.008 * math.sin(u * 73))):, x] = 0
    im = Image.merge('RGBA', [Image.fromarray(t)] * 3 + [Image.fromarray(a)])
    im = im.resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'))


def bar(name, seed, W=1600, H=260, n=3):
    """long thin stratus bars with pointed ends; lit underneath (tone 1 at the lower edge) for the dusk sky"""
    r = random.Random(seed)
    w, h = W * SS, H * SS
    a = np.zeros((h, w), 'uint8')
    t = np.full((h, w), 110, 'uint8')
    for k in range(n):
        cx, cy = r.uniform(0.35, 0.65) * w, (0.25 + 0.5 * k / max(1, n - 1)) * h
        L, th = r.uniform(0.30, 0.48) * w, r.uniform(0.07, 0.12) * h
        ph = [r.uniform(0, 6.28) for _ in range(4)]
        for x in range(int(max(0, cx - L)), int(min(w, cx + L))):
            u = (x - cx) / L
            e = (1 - abs(u) ** 2.2)
            up = th * e * (1.0 + 0.35 * math.sin(u * 9 + ph[0]) + 0.22 * math.sin(u * 23 + ph[1]))
            dn = th * e * (0.55 + 0.18 * math.sin(u * 13 + ph[2]))
            y0, y1 = int(max(0, cy - up)), int(min(h, cy + dn))
            a[y0:y1, x] = 255
            t[y0:y1, x] = 60
            t[int(cy - up * 0.15):y1, x] = 150
            t[int(cy + dn * 0.35):y1, x] = 255
    im = Image.merge('RGBA', [Image.fromarray(t)] * 3 + [Image.fromarray(a)]).resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'))


def stratus(name, seed, W=1800, H=420):
    """a ragged overcast ceiling strip: solid above, torn scalloped lower edge with two tone steps"""
    r = random.Random(seed)
    w, h = W * SS, H * SS
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    a = np.zeros((h, w), 'uint8')
    t = np.full((h, w), 90, 'uint8')
    for x in range(w):
        u = x / w
        e = min(1, 3.2 * u, 3.2 * (1 - u))
        e = e * e * (3 - 2 * e)
        lo = h * (0.62 + 0.16 * math.sin(u * 7 + ph[0]) + 0.07 * math.sin(u * 19 + ph[1]) + 0.05 * abs(math.sin(u * 47 + ph[2]))) * (0.45 + 0.55 * e)
        up = h * (0.10 + 0.06 * math.sin(u * 5 + ph[3]) + 0.04 * abs(math.sin(u * 31 + ph[4]))) * e + h * 0.30 * (1 - e) ** 2 + h * 0.03 * math.sin(u * 61 + ph[5])
        if e < 0.02 or lo - up < 4:
            continue
        th = min(1.0, (lo - up) / (h * 0.4))
        a[int(up):int(lo), x] = 255
        t[int(lo - h * 0.10 * th):int(lo), x] = 10
        t[int(up):int(up + h * 0.06 * th), x] = 235
        t[int(up + h * 0.06 * th):int(up + h * 0.14 * th), x] = 160
    Image.merge('RGBA', [Image.fromarray(t)] * 3 + [Image.fromarray(a)]).resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))


def smoke(name, seed, N=512):
    """a soft drawn smoke puff: a cauliflower of discs, two tones, the edge feathered"""
    r = random.Random(seed)
    tone = Image.new('L', (N, N), 110)
    al = Image.new('L', (N, N), 0)
    dt, da = ImageDraw.Draw(tone), ImageDraw.Draw(al)
    ps = [(N / 2 + r.gauss(0, N * 0.13), N / 2 + r.gauss(0, N * 0.11), N * r.uniform(0.10, 0.2)) for _ in range(18)]
    ps = [(min(max(x, q + N * 0.1), N * 0.9 - q), min(max(y, q + N * 0.1), N * 0.9 - q), q) for x, y, q in ps]
    ps.sort(key=lambda p: p[1])
    for x, y, q in ps:
        da.ellipse((x - q, y - q, x + q, y + q), fill=255)
        dt.ellipse((x - q, y - q, x + q, y + q), fill=90)
        dt.ellipse((x - q * 0.95, y - q * 1.05, x + q * 0.6, y + q * 0.5), fill=200)
    al = al.filter(ImageFilter.GaussianBlur(N * 0.035))
    tone = tone.filter(ImageFilter.GaussianBlur(N * 0.022))
    Image.merge('RGBA', [tone] * 3 + [al]).save(os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for i in range(5):
        cumulus(f'cum{i}', 11 + i * 7, humps=3 + i % 3, tall=0.72 + 0.06 * (i % 3))
    for i in range(3):
        bar(f'bar{i}', 40 + i, n=2 + i % 2)
        stratus(f'str{i}', 70 + i)
    for i in range(4):
        smoke(f'smk{i}', 90 + i)
    print('textures ->', OUT)
