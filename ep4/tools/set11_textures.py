"""SET 11 textures, drawn with Pillow (Blender's Python has no PIL): the decree sheet (abstract type, red seal, no words),
the corridor's encaustic tiles (7-tile repeat), the Haitian flag (blue over red, toned ~10 %, the arms panel, no lettering).
  python ep4/tools/set11_textures.py      -> ep4/blender/assets/set11/*.png"""
import math, os, random
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'ep4', 'blender', 'assets', 'set11')


def decree_image(path):
    W, H = 840, 1080
    im = Image.new('RGB', (W, H), (236, 226, 200))
    d = ImageDraw.Draw(im)
    rnd = random.Random(19)
    for i in range(30000):                         # rag fibre tooth
        x, y = rnd.randrange(W), rnd.randrange(H)
        v = rnd.randint(-12, 6)
        d.point((x, y), fill=(236 + v, 226 + v, 200 + v))
    d.rectangle((300, 70, 540, 84), fill=(70, 62, 58))          # heading block (abstract, no words)
    d.rectangle((250, 100, 590, 108), fill=(110, 100, 92))
    y = 160
    while y < 900:
        x = 90 + (40 if (y // 26) % 9 == 0 else 0)
        while x < 750:
            wl = rnd.randint(18, 70)
            d.rectangle((x, y, min(750, x + wl), y + 7), fill=(58, 54, 52))
            x += wl + rnd.randint(9, 14)
        y += 26 if rnd.random() > 0.08 else 52
    d.rectangle((480, 930, 700, 936), fill=(70, 62, 58))       # signature rule
    cx, cy = 690, 985                                         # red wax seal, lower right
    for r, c in ((62, (122, 22, 20)), (54, (160, 34, 28)), (40, (138, 26, 22)), (24, (168, 44, 34))):
        d.ellipse((cx - r, cy - r * 0.95, cx + r, cy + r * 0.95), fill=c)
    for a in range(0, 360, 30):
        x2, y2 = cx + 30 * math.cos(math.radians(a)), cy + 30 * math.sin(math.radians(a))
        d.line((cx, cy, x2, y2), fill=(120, 20, 18), width=3)
    for yy in (360, 720):                                     # the fold lines, faintly
        d.line((0, yy, W, yy), fill=(214, 204, 178), width=3)
    im.save(path)
    return path




def tile_texture(path):
    """encaustic cement tiles, a 7-tile repeat of the plate's green / cream / grey motifs (one image = 7 x 7 tiles)"""
    T = 64
    im = Image.new('RGB', (T * 7, T * 7), (196, 192, 178))
    d = ImageDraw.Draw(im)
    G, C, Gy = (47, 84, 70), (226, 216, 190), (150, 150, 140)
    rnd = random.Random(3)
    for i in range(7):
        for j in range(7):
            x, y = i * T, j * T
            v = rnd.randint(-8, 8)
            base = tuple(max(0, min(255, c + v)) for c in C)
            d.rectangle((x, y, x + T - 1, y + T - 1), fill=base)
            k = (i + 2 * j) % 4
            if k == 0:
                d.polygon([(x + T // 2, y + 4), (x + T - 4, y + T // 2), (x + T // 2, y + T - 4), (x + 4, y + T // 2)], fill=G)
                d.polygon([(x + T // 2, y + 18), (x + T - 18, y + T // 2), (x + T // 2, y + T - 18), (x + 18, y + T // 2)], fill=C)
            elif k == 1:
                d.polygon([(x, y), (x + T // 2, y), (x, y + T // 2)], fill=G)
                d.polygon([(x + T, y + T), (x + T // 2, y + T), (x + T, y + T // 2)], fill=G)
                d.rectangle((x + 20, y + 20, x + T - 20, y + T - 20), fill=Gy)
            elif k == 2:
                for s in range(0, T, 16):
                    d.polygon([(x + s, y + T), (x + s + 8, y + T - 14), (x + s + 16, y + T)], fill=G)
                    d.polygon([(x + s, y), (x + s + 8, y + 14), (x + s + 16, y)], fill=G)
            else:
                d.ellipse((x + 12, y + 12, x + T - 12, y + T - 12), outline=G, width=6)
            d.rectangle((x, y, x + T - 1, y + T - 1), outline=(120, 116, 104), width=1)
    d.line((2 * T + 10, 1 * T + 5, 2 * T + 40, 1 * T + 50), fill=(90, 86, 78), width=2)       # two cracks
    d.line((5 * T + 6, 4 * T + 30, 5 * T + 55, 4 * T + 20), fill=(90, 86, 78), width=2)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


def flag_image(path):
    im = Image.new('RGB', (480, 300), (0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 480, 150), fill=(36, 64, 128))            # blue over red, toned ~10 %
    d.rectangle((0, 150, 480, 300), fill=(170, 40, 40))
    d.rectangle((190, 100, 290, 200), fill=(232, 228, 214))       # the arms panel (a palm, no lettering)
    d.rectangle((236, 120, 244, 185), fill=(90, 70, 50))
    for k in range(6):
        a = math.radians(200 + k * 28)
        d.line((240, 122, 240 + 34 * math.cos(a), 122 + 18 * math.sin(a)), fill=(60, 110, 60), width=6)
    d.rectangle((205, 178, 275, 192), fill=(60, 110, 60))
    im.save(path)
    return path


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    decree_image(os.path.join(OUT, 'decree.png'))
    tile_texture(os.path.join(OUT, 'tiles.png'))
    flag_image(os.path.join(OUT, 'flag.png'))
    print('textures ->', OUT)
