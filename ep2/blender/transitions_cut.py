"""Ep 2 transitions: the 2D steps, the render queue and the assembly (24 fps, 960x540).
  python ep2/blender/transitions_cut.py tex        newsprint sheet texture (for press_sheet and the 2D paper)
  python ep2/blender/transitions_cut.py page       the engraving (from the mine render's last frame) and the newsboy's
                                                   Journal page texture (pa3 repainted, 8x) + its picture corners
  python ep2/blender/transitions_cut.py run <job>...   render jobs one Blender at a time (waits while any blender.exe
                                                   runs): mine wire wire_exit press_sheet fp_journal; env FRAMES/SCALE
  python ep2/blender/transitions_cut.py cut [name...]  assemble wire_ride, blast_newsprint, mine_frontpage + contact sheets
"""
import glob, json, math, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = 'C:/Imperialism-Video/.claude/worktrees/american-imperialism-ep2-6731ee'
BL = 'C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe'
FR = 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/transitions'
BLAST = 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/maine_blast/blast'
PREV = os.path.join(REPO, 'tests', 'ep2_preview', 'transitions')
TEX = os.path.join(PREV, '_tex')
NEWS = 'C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in/tex_newsprint.jpg'
PA3 = os.path.join(REPO, 'tests', 'lookdev', 'assets', 'sprites', 'c_newsboy', 'pa3.png')
W, H = 960, 540
INK = np.array([28, 25, 21], np.float32)
JOBS = {'mine': ('transitions.py', False), 'wire': ('transitions.py', False), 'wire_exit': ('transitions_parkrow.py', True),
        'press_sheet': ('transitions_parkrow.py', True), 'fp_journal': ('transitions_parkrow.py', True)}


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def blur(a, r):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)) if a.dtype != np.uint8 else Image.fromarray(a)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)


# ---------------------------------------------------------------- textures
def newsprint(size=None):
    """the Flow newsprint, calmed for a fresh sheet: the creases and stains turned well down, the fibres and flecks kept"""
    a = np.asarray(Image.open(NEWS).convert('RGB')).astype(np.float32)
    big = blur(a, 40)
    det = a - blur(a, 3)
    mid = blur(a, 3) - big
    base = np.array([238, 230, 210], np.float32)
    out = base + (big - big.mean((0, 1))) * 0.22 + mid * 0.3 + det * 0.9
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    return im.resize(size, Image.LANCZOS) if size else im


def tex():
    os.makedirs(TEX, exist_ok=True)
    im = newsprint()
    im.save(os.path.join(TEX, 'newsprint_sheet.jpg'), quality=94)
    im.resize((W, H), Image.LANCZOS).save(os.path.join(TEX, 'newsprint_960.png'))
    # the clerk's writing-hand cards with a soft hand shadow on the pad (light from the lamp, upper right and behind)
    spr = os.path.join(REPO, 'tests', 'lookdev', 'assets', 'sprites', 'c_hand_write')
    for c in ('pa1', 'pa2', 'pa3'):
        im = Image.open(os.path.join(spr, c + '.png')).convert('RGBA')
        a = np.asarray(im).astype(np.float32)
        al = a[..., 3] / 255.0
        hand = (((a[..., 0] - a[..., 2]) > 45) | (a[..., :3].sum(2) < 330)) & (al > 0.5)
        hm = np.asarray(Image.fromarray((hand * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255
        shd = np.asarray(Image.fromarray((hm * 255).astype(np.uint8)).transform(im.size, Image.AFFINE, (1, 0, 12, 0, 1, -16)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
        k = 1 - 0.38 * shd * (1 - hm) * al
        a[..., :3] *= k[..., None]
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(TEX, f'hand_write_{c}_sh.png'))
    # the office form: the Flow telegraph form cropped off its wooden ground
    Image.open('C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in/tex_telegraph_form.jpg').convert('RGB').crop((80, 30, 1298, 735)).save(os.path.join(TEX, 'telegraph_form.jpg'), quality=94)
    # the writing hand cut off its pad (skin, pencil, cuff, sleeve: the largest connected shape), a soft shadow of it,
    # and where the pencil's tip is in each cell
    import scipy.ndimage as nd
    tips = {}
    for c in ('pa1', 'pa2', 'pa3'):
        im = Image.open(os.path.join(spr, c + '.png')).convert('RGBA')
        a = np.asarray(im).astype(int)
        al = a[..., 3] > 128
        R_, B_ = a[..., 0], a[..., 2]
        hand = (((R_ - B_) > 45) | (a[..., :3].sum(2) < 330) | ((a[..., :3].min(2) > 215) & ((R_ - B_) < 18))) & al
        m = np.asarray(Image.fromarray((hand * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
        lab, n = nd.label(m)
        sz = nd.sum(m, lab, range(1, n + 1))
        m = lab == (int(np.argmax(sz)) + 1)
        ys, xs = np.where(m)
        k = int(np.argmax(ys - xs * 1.0))
        tips[c] = (int(xs[k]), int(ys[k]))
        mm = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
        cut = im.copy()
        cut.putalpha(Image.fromarray(np.minimum(np.asarray(mm), np.asarray(im.getchannel('A')))))
        cut.save(os.path.join(TEX, f'hand_write_{c}_cut.png'))
        shd = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))
        sh = Image.new('RGBA', im.size, (20, 14, 10, 0))
        sh.putalpha(shd.point(lambda v: int(v * 0.42)))
        sh.save(os.path.join(TEX, f'hand_write_{c}_shadow.png'))
    json.dump(tips, open(os.path.join(TEX, 'hand_write_tips.json'), 'w'))
    print('tex written')


def engrave(rgb, wl=247):
    """a line engraving of an RGB frame: tone as variable-width hatching (diagonal in the sky, level lines in the water
    below row `wl`, cross-hatched in the darks), outlines from the edges, ink on newsprint. Returns (image, ink alpha)"""
    a = np.asarray(rgb.convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    g = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
    lo, hi = np.percentile(g, 1.5), np.percentile(g, 99.3)
    t = np.clip((g - lo) / max(1e-4, hi - lo), 0, 1) ** 0.55
    t = blur(t * 255, 0.8) / 255.0
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    def lines(u, period, width):
        d = np.abs(((u / period) % 1.0) - 0.5) * 2.0          # 0 on the line's centre, 1 midway between lines
        return np.clip((width - d) / 0.18 + 0.5, 0, 1)
    under = (Y > wl).astype(np.float32)
    w1 = np.clip((1.0 - t) * 1.05, 0, 1)
    sky = lines((X + Y) * 0.7071, 4.2, w1)
    water = lines(Y + 1.2 * np.sin(X / 23.0), 3.6, w1)
    l1 = sky * (1 - under) + water * under
    w2 = np.clip((0.42 - t) / 0.42, 0, 1) * 0.9
    l2 = lines((X - Y) * 0.7071, 4.2, w2)
    gb = blur(t * 255, 1.3) / 255.0
    gx = np.zeros_like(gb); gy = np.zeros_like(gb)
    gx[:, 1:-1] = gb[:, 2:] - gb[:, :-2]
    gy[1:-1, :] = gb[2:, :] - gb[:-2, :]
    mag = np.sqrt(gx * gx + gy * gy)
    edge = np.clip((mag - 0.06) / 0.08, 0, 1)
    ink = np.clip(np.maximum(np.maximum(l1, l2 * (t < 0.5)), edge), 0, 1)
    ink[t > 0.94] *= 0.0                                         # the brightest light stays bare paper (the burst)
    paper = np.asarray(Image.open(os.path.join(TEX, 'newsprint_960.png')).convert('RGB')).astype(np.float32)
    out = paper * (1 - ink[..., None] * 0.93) + INK * ink[..., None] * 0.93
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), ink


def homography(src, dst):
    """3x3 H with dst ~ H @ src (four point pairs)"""
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(b, float))
    return np.append(h, 1.0).reshape(3, 3)


def apply_h(Hm, p):
    v = Hm @ np.array([p[0], p[1], 1.0])
    return (v[0] / v[2], v[1] / v[2])


def page():
    """the engraving and the newsboy's front page (neutral bars only, no words), painted into the sprite pa3 at 8x"""
    frames = sorted(glob.glob(os.path.join(FR, 'mine', '[0-9][0-9][0-9][0-9].png')))
    eng, _ = engrave(Image.open(frames[-1]))
    eng.save(os.path.join(TEX, 'engraving.png'))
    PW, PH = 1000, 1520
    paper = newsprint().rotate(90, expand=True).resize((PW, PH), Image.LANCZOS)
    pa = np.asarray(paper).astype(np.float32)
    pa = pa / pa.mean((0, 1)) * np.array([242, 231, 197], np.float32)      # the sprite's own paper tone
    paper = Image.fromarray(np.clip(pa, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(paper)
    ink, grey = (28, 25, 21), (104, 97, 86)
    d.rectangle([30, 20, 970, 24], fill=ink)
    d.rectangle([30, 28, 970, 29], fill=ink)
    # the nameplate: a row of heavy blocks (letter-sized, no letters), framed by two "ears"
    x = 200
    for wdt in (78, 64, 70, 58, 74, 52, 80, 66, 60):
        d.rounded_rectangle([x, 46, x + wdt, 116], radius=10, fill=ink)
        x += wdt + 9
    for ex in (40, 830):
        d.rectangle([ex, 48, ex + 130, 114], outline=ink, width=3)
        for r_ in range(4):
            d.rectangle([ex + 14, 60 + r_ * 13, ex + 116, 64 + r_ * 13], fill=grey)
    d.rectangle([30, 128, 970, 131], fill=ink)
    for x0, x1 in ((40, 230), (400, 600), (770, 960)):
        d.rectangle([x0, 140, x1, 146], fill=grey)
    d.rectangle([30, 156, 970, 157], fill=ink)
    # the banner headline: one line of huge word blocks, a second deck smaller
    x = 36
    for wdt in (190, 120, 250, 160, 190):
        d.rectangle([x, 176, x + wdt, 286], fill=ink)
        x += wdt + 18
    x = 120
    for wdt in (150, 90, 210, 130, 140):
        d.rectangle([x, 304, x + wdt, 344], fill=ink)
        x += wdt + 16
    # the picture, framed
    EX0, EY0, EX1, EY1 = 30, 368, 970, 368 + 602
    e = eng.crop((int((W - H * (EX1 - EX0) / (EY1 - EY0)) / 2), 0, int((W + H * (EX1 - EX0) / (EY1 - EY0)) / 2), H)).resize((EX1 - EX0, EY1 - EY0), Image.LANCZOS)
    ea = np.asarray(e).astype(np.float32)
    pb = np.asarray(paper.crop((EX0, EY0, EX1, EY1))).astype(np.float32)
    pn = np.asarray(Image.open(os.path.join(TEX, 'newsprint_960.png')).convert('RGB').resize((EX1 - EX0, EY1 - EY0))).astype(np.float32)
    ea = pb * (ea / np.maximum(pn, 1))                           # the ink multiplied into this page's paper
    paper.paste(Image.fromarray(np.clip(ea, 0, 255).astype(np.uint8)), (EX0, EY0))
    d.rectangle([EX0 - 4, EY0 - 4, EX1 + 4, EY1 + 4], outline=ink, width=3)
    d.rectangle([280, EY1 + 16, 720, EY1 + 26], fill=grey)
    # four columns of text bars under it, with short bold heads and column rules
    cw = (940 - 3 * 20) / 4
    for c in range(4):
        x0 = 30 + c * (cw + 20)
        y = EY1 + 48
        d.rectangle([x0 + 20, y, x0 + cw - 20, y + 14], fill=ink)
        y += 30
        k = 0
        while y < PH - 24:
            ind = 18 if k % 9 == 0 else 0
            end = cw - (60 if k % 9 == 8 else 0)
            d.rectangle([x0 + ind, y, x0 + end, y + 6], fill=grey)
            y += 14
            k += 1
        if c:
            d.rectangle([x0 - 11, EY1 + 44, x0 - 10, PH - 20], fill=grey)
    paper.save(os.path.join(TEX, 'journal_page_flat.png'))
    # into the sprite: the right-hand page's printed area, at 8x
    S = 8
    spr = Image.open(PA3).convert('RGBA')
    big = spr.resize((spr.width * S, spr.height * S), Image.LANCZOS)
    quad = [(147.5, 153.5), (263.0, 129.5), (257.5, 292.5), (148.0, 317.5)]           # TL TR BR BL (sprite px)
    dq = [(x * S, y * S) for x, y in quad]
    rect = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
    Hm = homography(dq, rect)                                     # output px -> page px
    coef = (Hm / Hm[2, 2]).flatten()[:8]
    warped = paper.convert('RGBA').transform(big.size, Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
    mask = Image.new('L', big.size, 0)
    ImageDraw.Draw(mask).polygon(dq, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    out = big.copy()
    out.paste(warped, (0, 0), mask)
    # the thumb over the page's right edge goes back on top
    bx = (int(244 * S), int(178 * S), int(274 * S), int(234 * S))
    reg = np.asarray(big.crop(bx)).astype(np.float32)
    skin = np.clip(((reg[..., 0] - reg[..., 1]) - 28) / 14, 0, 1) * (reg[..., 3] > 128)
    sk = Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    out.paste(big.crop(bx), bx[:2], sk)
    a_out = np.asarray(out).copy()
    a_out[..., 3] = np.asarray(big)[..., 3]                       # keep the sprite's own outline
    Image.fromarray(a_out).save(os.path.join(TEX, 'pa3_journal.png'))
    Hi = np.linalg.inv(Hm)
    corners = [apply_h(Hi, p) for p in ((EX0, EY0), (EX1, EY0), (EX1, EY1), (EX0, EY1))]
    json.dump({'size': list(big.size), 'engraving': corners, 'page_centre': apply_h(Hi, (PW / 2, PH / 2))},
              open(os.path.join(TEX, 'pa3_journal.json'), 'w'), indent=1)
    out.crop((100 * S, 100 * S, 274 * S, 340 * S)).resize((174 * 3, 240 * 3), Image.LANCZOS).save(os.path.join(TEX, '_check_pa3_page.png'))
    print('page written', corners)


# ---------------------------------------------------------------- the render queue
def blender_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq blender.exe', '/NH'], capture_output=True, text=True).stdout
    return 'blender.exe' in out.lower()


def wait_free():
    n = 0
    while blender_running():
        if n % 10 == 0:
            print(time.strftime('%H:%M:%S'), 'waiting: another blender.exe is running', flush=True)
        n += 1
        time.sleep(30)
    time.sleep(3)
    while blender_running():
        time.sleep(30)


def run(job):
    script, cards = JOBS[job]
    os.makedirs(PREV, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    if cards:
        env['CARDS'] = '1'
    args = [BL, '-b', '--python', f'{REPO}/render/utf8.py']
    if cards:
        args += ['--python', f'{REPO}/render/cards_hook.py']
    args += ['--python', f'{REPO}/ep2/blender/{script}', '--', FR, os.environ.get('SCALE', '50'), job]
    wait_free()
    t = time.time()
    print(time.strftime('%H:%M:%S'), 'render', job, os.environ.get('FRAMES', 'all'), flush=True)
    with open(os.path.join(PREV, f'_log_{job}.txt'), 'w', encoding='utf-8') as fh:
        r = subprocess.run(args, env=env, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
    print(time.strftime('%H:%M:%S'), 'done', job, 'rc', r.returncode, round((time.time() - t) / 60, 1), 'min', flush=True)


# ---------------------------------------------------------------- assembly
def load(p):
    return np.asarray(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)


def frames(d):
    return sorted(glob.glob(os.path.join(d, '[0-9][0-9][0-9][0-9].png')))


WHITE = np.full((H, W, 3), 255.0, np.float32)


def mix(a, b, k):
    return a * (1 - k) + b * k


def zoom(a, s, cx=0.5, cy=0.5):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    w, h = W / s, H / s
    x0, y0 = cx * W - w / 2, cy * H - h / 2
    return np.asarray(im.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)).astype(np.float32)


def write(name, seq):
    d = os.path.join(FR, '_cut', name)
    os.makedirs(d, exist_ok=True)
    for p in glob.glob(os.path.join(d, '*.png')):
        os.remove(p)
    for i, a in enumerate(seq):
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(d, f'{i:04d}.png'))
    mp4 = os.path.join(PREV, f'{name}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(d, '%04d.png'), '-c:v', 'libx264', '-crf', '18',
                    '-preset', 'medium', '-pix_fmt', 'yuv420p', mp4], check=True)
    contact(name, frames(d))
    print('wrote', mp4, len(seq), 'frames', round(len(seq) / 24, 2), 's', flush=True)


def contact(name, pngs, n=16):
    pick = [pngs[round(i * (len(pngs) - 1) / (n - 1))] for i in range(n)] if len(pngs) >= n else pngs
    w, h = 320, 180
    sheet = Image.new('RGB', (w * 4, (h + 16) * ((len(pick) + 3) // 4)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(pick):
        x, y = (i % 4) * w, (i // 4) * (h + 16)
        sheet.paste(Image.open(p).convert('RGB').resize((w, h)), (x, y + 16))
        dr.text((x + 4, y + 2), f'{name} f{int(os.path.basename(p)[:4])}', fill=(220, 220, 220))
    sheet.save(os.path.join(PREV, f'_contact_{name}.jpg'), quality=86)


def cut_wire():
    A = frames(os.path.join(FR, 'wire'))                         # 0..41 Havana, 42..118 the tunnel
    B = frames(os.path.join(FR, 'wire_exit'))                    # 74
    seq = []
    for i, p in enumerate(A):
        a = load(p)
        k = {39: 0.25, 40: 0.65, 41: 1.0, 42: 1.0, 43: 0.6, 44: 0.25}.get(i, 0.0)
        if i >= len(A) - 5:
            k = max(k, (i - (len(A) - 6)) / 5.0) ** 1.4
        seq.append(mix(a, WHITE, k))
    for i, p in enumerate(B):
        k = [1.0, 0.8, 0.55, 0.32, 0.14, 0.04][i] if i < 6 else 0.0
        seq.append(mix(load(p), WHITE, k))
    write('wire_ride', seq)


def cut_blast():
    """blast, burn and sink as rendered (ch 6 0.00 -> 13.9 s), a gentle dip to white over the end of sink, the paper's
    fibres and tone easing up out of the white, a long soft dissolve into the sheet on the press-room table, then its
    pull-out to the aisle view (it runs on to the mine picture at ch 6 ~20.8 s)"""
    MB_ = os.path.dirname(BLAST)
    A = frames(BLAST) + frames(os.path.join(MB_, 'burn'))
    S = frames(os.path.join(MB_, 'sink'))[:84]                 # sink to 13.92 s
    B = frames(os.path.join(FR, 'press_sheet'))
    paper = np.asarray(Image.open(os.path.join(TEX, 'newsprint_960.png')).convert('RGB')).astype(np.float32)
    fib = 255.0 - np.clip((blur(paper, 0.1) - blur(paper, 2.0)) * -2.2, 0, 255)[..., :1].repeat(3, 2)
    def ss(x):                                                 # smootherstep
        x = min(1.0, max(0.0, x))
        return x * x * x * (x * (6 * x - 15) + 10)
    seq = [load(p) for p in A]
    ND = 30                                                    # the dip: the last 30 frames of sink ease to white
    for i, p in enumerate(S):
        seq.append(mix(load(p), WHITE, ss((i - (len(S) - ND)) / ND) ** 1.2))
    for i in range(8):                                         # a short breath of white
        seq.append(WHITE.copy())
    NG = 36                                                    # the fibres, then the tone, ease up out of the white
    for i in range(NG):
        x = (i + 1) / NG
        a = mix(WHITE, np.minimum(WHITE, fib), ss(x / 0.7) * 0.85)
        a = mix(a, paper, ss((x - 0.2) / 0.8))
        seq.append(a)
    NX = 20                                                    # long soft dissolve into the sheet (which settles, then pulls out)
    for i in range(NX):
        seq.append(mix(paper, load(B[i]), ss((i + 1) / NX)))
    for p in B[NX:]:
        seq.append(load(p))
    print('blast_newsprint: white full at', round((len(A) + len(S)) / 24, 2), 's; paper full at', round((len(A) + len(S) + 8 + NG) / 24, 2), 's')
    write('blast_newsprint', seq)


def cut_mine():
    A = frames(os.path.join(FR, 'mine'))
    B = frames(os.path.join(FR, 'fp_journal'))
    seq = [load(p) for p in A]
    frz = seq[-1]
    eng = np.asarray(Image.open(os.path.join(TEX, 'engraving.png')).convert('RGB')).astype(np.float32)
    g = frz.mean(2, keepdims=True).repeat(3, 2)
    desat = mix(frz, g * 0.9 + 18, 0.85)
    NE = 30
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    jitter = (np.sin(Y / 7.0) * 6 + np.sin(Y / 23.0 + 1) * 10)
    for e in range(NE):
        s = 1.0 + 0.035 * e / NE
        if e < 3:                                                # the freeze: a pop of light, then the colour drains
            a = mix(frz, WHITE, [0.55, 0.25, 0.08][e])
            a = mix(a, desat, e / 3)
        else:
            xw = smooth((e - 3) / 20) * (W * 1.2) - W * 0.1   # the roller's edge sweeping left to right
            m = np.clip((xw + jitter - X) / 26.0, 0, 1)[..., None]
            band = np.exp(-((X - xw - jitter) / 14.0) ** 2)[..., None] * (1 - smooth((e - 21) / 3))
            a = mix(desat, eng, m)
            a = a * (1 - band * 0.35)
        seq.append(zoom(a, s))
    # cross into the 3D page: the last 6 engraving frames dissolve into the close-up on the boy's page (which holds)
    for i, p in enumerate(B):
        b = load(p)
        if i < 6:
            seq[-6 + i] = mix(seq[-6 + i], b, smooth((i + 1) / 6))
        else:
            seq.append(b)
    write('mine_frontpage', seq)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'tex':
        tex()
    elif cmd == 'page':
        page()
    elif cmd == 'run':
        for j in sys.argv[2:]:
            run(j)
    elif cmd == 'cut':
        names = sys.argv[2:] or ['wire_ride', 'blast_newsprint', 'mine_frontpage']
        for n in names:
            {'wire_ride': cut_wire, 'blast_newsprint': cut_blast, 'mine_frontpage': cut_mine}[n]()
