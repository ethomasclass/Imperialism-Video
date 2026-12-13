"""SET 6 textures, drawn with Pillow (Blender's Python has none) -> ep4/blender/assets/set06/
  ancon_hull.png    the Ancon's hull side: black, white sheer strake, a porthole row, red boot-top (u along the hull,
                    v = (z + 8) / 14, z from the waterline: keel -8, deck about +5.5)
  ancon_house.png   the white midships house: window / porthole rows, rust weeping
  box_hull.png      the 1999 container ship's hull: navy over red, a pale draft-mark band, rust streaks
  rivets.png        tileable steel plate seams and rivet rows (gates), 1 m tile
  flag_us48.png     1914 (48 stars), flag_us50.png 1999, flag_pa.png Panama (quartered, two stars)
  python ep4/tools/set06_textures.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'ep4', 'blender', 'assets', 'set06')
os.makedirs(OUT, exist_ok=True)
R = random.Random(1914)


def star(dr, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    dr.polygon(pts, fill=fill)


def flag_us(n50=True, W=1520, H=800):
    im = Image.new('RGB', (W, H), '#f2ede2')
    dr = ImageDraw.Draw(im)
    sh = H / 13
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle((0, i * sh, W, (i + 1) * sh), fill='#b3262f')
    cw, ch = W * 0.4, sh * 7
    dr.rectangle((0, 0, cw, ch), fill='#2a3466')
    if n50:
        for r in range(9):
            k = 6 if r % 2 == 0 else 5
            for c in range(k):
                x = cw / 12 * (2 * c + 1 + (0 if r % 2 == 0 else 1))
                y = ch / 10 * (r + 1)
                star(dr, x, y, ch * 0.0616 * 1.0, '#f2ede2')
    else:
        for r in range(6):
            for c in range(8):
                star(dr, cw / 8 * (c + 0.5), ch / 6 * (r + 0.5), ch * 0.06, '#f2ede2')
    return im


def flag_pa(W=1200, H=800):
    im = Image.new('RGB', (W, H), '#f2ede2')
    dr = ImageDraw.Draw(im)
    dr.rectangle((W / 2, 0, W, H / 2), fill='#c8262e')
    dr.rectangle((0, H / 2, W / 2, H), fill='#1f3f8f')
    star(dr, W / 4, H / 4, H * 0.13, '#1f3f8f')
    star(dr, 3 * W / 4, 3 * H / 4, H * 0.13, '#c8262e')
    return im


def ancon_hull(W=4096, H=640):
    im = Image.new('RGB', (W, H), '#24201d')
    dr = ImageDraw.Draw(im)
    v = lambda z: H - (z + 8) / 14 * H                     # z (m from the waterline) -> pixel row
    dr.rectangle((0, v(-0.4), W, v(-8)), fill='#8e3a30')    # red bottom up to the boot-top
    dr.rectangle((0, v(0.15), W, v(-0.4)), fill='#e8e0cf')  # white boot-top line
    dr.rectangle((0, v(6), W, v(5.2)), fill='#e8e0cf')      # white sheer strake (upper edge)
    # plating: faint vertical butts and horizontal seams
    for i in range(0, W, 46):
        dr.line((i, v(5.1), i, v(0.2)), fill='#2c2723', width=2)
    for z in (1.4, 2.7, 4.0):
        dr.line((0, v(z), W, v(z)), fill='#1c1916', width=2)
    # porthole rows (two runs, a gap amidships for the cargo hatches' bulkheads)
    for z, x0, x1, step in ((3.4, 0.08, 0.40, 38), (3.4, 0.55, 0.9, 38), (2.0, 0.28, 0.64, 52)):
        for x in range(int(W * x0), int(W * x1), step):
            dr.ellipse((x - 6, v(z) - 6, x + 6, v(z) + 6), fill='#0d0c0b', outline='#5a544c')
    # rust weeping under scuppers and hawse pipes
    for _ in range(70):
        x = R.randint(0, W)
        z = R.uniform(2.5, 5.0)
        L = R.randint(20, 90)
        dr.line((x, v(z), x + R.randint(-3, 3), v(z) + L), fill=R.choice(['#3d2c22', '#4a3326', '#2f2620']), width=R.randint(2, 5))
    # hawse pipe near the bow (u ~0.97) and the ship's name plate at the bow and stern (blank, white)
    dr.ellipse((W * 0.965 - 18, v(3.8) - 14, W * 0.965 + 18, v(3.8) + 14), fill='#0e0d0c', outline='#6a5f55', width=3)
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    return im


def ancon_house(W=2048, H=256):
    im = Image.new('RGB', (W, H), '#e9e2d1')
    dr = ImageDraw.Draw(im)
    for x in range(30, W, 64):
        dr.ellipse((x - 9, 80 - 9, x + 9, 80 + 9), fill='#2a2826', outline='#8a8478', width=2)
    for x in range(10, W, 128):
        dr.rectangle((x, 150, x + 46, 205), fill='#3a3530', outline='#9a9384', width=3)
    for _ in range(40):
        x = R.randint(0, W)
        dr.line((x, R.randint(90, 140), x + R.randint(-2, 2), R.randint(160, 250)), fill=R.choice(['#c9b9a0', '#b9a58a']), width=R.randint(2, 4))
    dr.rectangle((0, 0, W, 10), fill='#c8bfae')
    return im.filter(ImageFilter.GaussianBlur(0.6))


def box_hull(W=4096, H=512):
    im = Image.new('RGB', (W, H), '#2f3a4c')
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, int(H * 0.62), W, H), fill='#8a3b2e')
    dr.rectangle((0, int(H * 0.60), W, int(H * 0.62)), fill='#d9d2c2')
    for i in range(0, W, 64):
        dr.line((i, 0, i, H * 0.6), fill='#2a3444', width=2)
    for _ in range(140):
        x = R.randint(0, W)
        y = R.randint(10, int(H * 0.4))
        dr.line((x, y, x + R.randint(-2, 2), y + R.randint(30, 140)), fill=R.choice(['#5a3e30', '#4c3a32', '#3c3a40']), width=R.randint(2, 6))
    for x in range(int(W * 0.04), W, int(W * 0.18)):           # draft marks
        for k in range(5):
            dr.rectangle((x, H * 0.45 + k * 22, x + 18, H * 0.45 + k * 22 + 6), fill='#d9d2c2')
    return im.filter(ImageFilter.GaussianBlur(0.7))


def rivets(W=512, H=512):
    im = Image.new('L', (W, H), 128)
    dr = ImageDraw.Draw(im)
    for y in (0, H // 2):                      # plate seams every 0.5 m with double rivet rows
        dr.line((0, y, W, y), fill=70, width=4)
        for yy in (y + 14, y + 30, y - 14 if y else H - 14):
            for x in range(8, W, 22):
                dr.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=190)
                dr.arc((x - 5, yy - 5, x + 5, yy + 5), 20, 160, fill=60, width=2)
    for x in (0, W // 2):
        dr.line((x, 0, x, H), fill=80, width=3)
        for y in range(10, H, 22):
            dr.ellipse((x + 12 - 4, y - 4, x + 12 + 4, y + 4), fill=185)
    return im.filter(ImageFilter.GaussianBlur(0.8))


if __name__ == '__main__':
    flag_us(False).save(os.path.join(OUT, 'flag_us48.png'))
    flag_us(True).save(os.path.join(OUT, 'flag_us50.png'))
    flag_pa().save(os.path.join(OUT, 'flag_pa.png'))
    ancon_hull().save(os.path.join(OUT, 'ancon_hull.png'))
    ancon_house().save(os.path.join(OUT, 'ancon_house.png'))
    box_hull().save(os.path.join(OUT, 'box_hull.png'))
    rivets().save(os.path.join(OUT, 'rivets.png'))
    print('set06 textures ->', OUT, sorted(os.listdir(OUT)))
