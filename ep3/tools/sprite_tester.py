"""Sprite facing tester: does a card set have every facing and a proper walk cycle before it goes into a scene?

  python ep3/tools/sprite_tester.py <set> [<set> ...] [--only cycles,coverage,walkaround] [--secs 14]
      <set> is a sprite set dir name (c_us_c9) or a costume (us_c9); outputs in tests/ep3_preview/sprite_test/:
  <set>_cycles.mp4 / .gif  every walk kit played in place as a loop (12 fps, each drawing held 2 frames, as the hook's
                           ~5 frames at 24), all directions side by side, labelled with the kit, its bearing, the cell
                           on screen and the frame count; under each loop the kit's frames as a numbered filmstrip.
                           A same-leg cycle or a turned frame shows as a hitch in the loop.
  <set>_standturn.mp4      (facing v3, Dec 1) the 16-direction walk-around's first half: the card STANDS and turns a
                           full circle (8 s) through the real hook: 16 directions for a v3 set (8 for v2), its
                           hysteresis and, for v3 / 'xfade' sets, the cross-fade; log <set>_standturn.txt with a
                           summary of the drawings used, their bearing spans and the fades
  <set>_walkaround.mp4     the card walking a slow full circle in a plain Blender scene through the real
                           render/cards_hook.py facing v2 picker, camera fixed (ep3/tools/sprite_walkaround.py), with a
                           per-frame log <set>_walkaround.txt; bearings that fall back to a still are summarised.
  <set>_coverage.jpg       turnaround angles (v2: the turn table's 8 bearings; v3: all 16 directions and the 9 drawn
                           stand bearings s000-s180, missing ones in red, plus each pose group's bearings; mirrors marked), walk kits with frame
                           counts, poses, and the gaps flagged in red: missing turnaround cells, missing kits, short
                           kits, walk bearings 0-180 with no kit within the hook's 50 degrees, and the set's own
                           'walk_notes' (written by the cutter from the spec: legs that don't alternate etc.).
Needs Pillow, numpy, ffmpeg on PATH; the walk-around needs Blender 4.1 (BLENDER env var or the default path below).
One Blender process at a time.
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SPRITES = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
OUT = os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test')
BLENDER = os.environ.get('BLENDER', 'C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe')
KITS = [('walk_toward', 'toward', 0), ('walk', '3/4 front', 45), ('walk_side', 'profile', 90),
        ('walk_away34', '3/4 back', 135), ('walk_away', 'back', 180)]
TURN_CELLS = [('ta1', 'front'), ('ta2', '3/4 front R'), ('ta3', 'profile R'), ('tb1', '3/4 back R'), ('tb2', 'back'),
              ('tb3', '3/4 front L')]
S_CELLS = [('s000', '0 front'), ('s022', '22.5'), ('s045', '45 3/4 front'), ('s067', '67.5'), ('s090', '90 profile'),
           ('s112', '112.5'), ('s135', '135 3/4 back'), ('s157', '157.5'), ('s180', '180 back')]   # facing v3 stand cells
WALK_TOL = 50.0
FPS, HOLD, PANEL_H = 12, 2, 360
BG, INK, RED, OK = (92, 96, 104), (240, 240, 240), (255, 90, 80), (140, 230, 140)


def font(sz):
    for f in ('arial.ttf', 'C:/Windows/Fonts/arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def costume_map():
    src = open(os.path.join(ROOT, 'render', 'cards_hook.py'), encoding='utf-8').read()
    return dict(re.findall(r"'([\w]+)':\s*'(c_[\w]+|queen\d)'", src))


def resolve(name):
    """(set dir, a costume for the hook) from a set name or a costume"""
    cm = costume_map()
    if name in cm:
        return cm[name], name
    nm = name if name.startswith('c_') else 'c_' + name
    cos = next((k for k, v in cm.items() if v == nm), None)
    return nm, cos


def load(setname):
    d = os.path.join(SPRITES, setname)
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    have = {f[:-4] for f in os.listdir(d) if f.endswith('.png')}
    return d, st, cells, have


def kits_of(st, have):
    """the kits the hook would accept (as cards_hook._walk_v2: 2+ frames, all present; 'walk' not the profile kit)"""
    out = []
    for key, label, b in KITS:
        q = st.get(key)
        if not q or len(q) < 2 or not all(x in have for x in q):
            continue
        if key == 'walk' and q == st.get('walk_side'):
            continue
        out.append((key, label, b, q))
    return out


def cell_img(d, nm, cache={}):
    p = os.path.join(d, nm + '.png')
    if p not in cache:
        cache[p] = Image.open(p).convert('RGBA')
    return cache[p]


# ---------------------------------------------------------------------------------------------------------- cycles
def cycles(setname):
    d, st, cells, have = load(setname)
    kits = kits_of(st, have)
    if not kits:
        print(setname, ': no walk kits')
        return None
    stand_h = st.get('stand_h', cells[st['stand']]['h'])
    ph = PANEL_H                          # figure box height; a standing figure fills 0.86 of it
    scale = 0.86 * ph / stand_h
    pw = max(int(max(cells[c]['w'] for _, _, _, q in kits for c in q) * scale) + 30, 190)
    strip_h = 70
    W, H = pw * len(kits), ph + 60 + strip_h + 26
    f1, f2 = font(17), font(13)
    longest = max(len(q) for *_, q in kits)
    n_frames = max(4 * longest * HOLD, 6 * FPS)          # at least 6 s, and at least 4 loops of the longest kit
    n_frames = int(math.ceil(n_frames / (longest * HOLD)) * longest * HOLD)
    tmp = tempfile.mkdtemp(prefix='cyc_')
    # the static part: labels and filmstrips
    base = Image.new('RGB', (W, H), BG)
    bd = ImageDraw.Draw(base)
    bd.text((8, H - 22), f'{setname}  walk kits in cycle order, {FPS} fps, each drawing {HOLD} frames  '
                         f'(heights as the hook scales them: cell h / stand {st["stand"]} h)', fill=INK, font=f2)
    for k, (key, label, b, q) in enumerate(kits):
        x0 = k * pw
        bd.rectangle([x0, 0, x0 + pw - 1, H - 30], outline=(70, 70, 76))
        bd.text((x0 + 8, 6), f'{label} ({b}°)', fill=INK, font=f1)
        bd.text((x0 + 8, 28), f'{key}: {len(q)} frames', fill=INK, font=f2)
        bd.line([x0 + 10, 60 + ph, x0 + pw - 10, 60 + ph], fill=(60, 60, 60), width=2)    # ground
        tw = (pw - 10) // len(q)
        for j, c in enumerate(q):
            im = cell_img(d, c)
            s = min((strip_h - 14) / stand_h, (tw - 4) / im.width)
            t = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            tx, ty = x0 + 5 + j * tw, 64 + ph + strip_h - t.height
            base.paste(t, (tx + (tw - t.width) // 2, ty), t)
            bd.text((tx + 2, 64 + ph), f'{j + 1}:{c}', fill=(220, 220, 150), font=font(10))
    for f in range(n_frames):
        fr = base.copy()
        dr = ImageDraw.Draw(fr)
        for k, (key, label, b, q) in enumerate(kits):
            j = (f // HOLD) % len(q)
            c = q[j]
            im = cell_img(d, c)
            t = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
            x0 = k * pw
            fr.paste(t, (x0 + (pw - t.width) // 2, 60 + ph - t.height), t)
            dr.text((x0 + 8, 44), f'{j + 1}/{len(q)}  {c}', fill=OK, font=f2)
            # highlight the current frame in the filmstrip
            tw = (pw - 10) // len(q)
            dr.rectangle([x0 + 5 + j * tw, 62 + ph, x0 + 5 + (j + 1) * tw - 2, 62 + ph + strip_h], outline=OK, width=2)
        fr.save(os.path.join(tmp, f'{f:04d}.png'))
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, f'{setname}_cycles.mp4')
    gif = os.path.join(OUT, f'{setname}_cycles.gif')
    ff = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png')]
    subprocess.run(ff + ['-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', mp4], check=True)
    subprocess.run(ff + ['-vf', 'scale=iw*0.6:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse',
                         gif], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print('cycles ->', mp4)
    return mp4


# -------------------------------------------------------------------------------------------------------- coverage
def gaps(st, have, kits):
    out = []
    if st.get('facing', 1) >= 3:
        # (Dec 1) cells are filed at their real drawn bearing: a 22.5 slot with nothing drawn within 11.25 is missing
        miss = st.get('missing')
        if miss is None:
            miss = [label for c, label in S_CELLS if c not in have]
        if miss:
            out.append('stand bearings missing (the picker uses the nearest drawn one): ' + ', '.join(f'{m} deg' for m in miss))
    for c, label in (() if st.get('facing', 1) >= 3 else TURN_CELLS):
        if c not in have:
            alt = {'tb3': 'ta2 mirrored', 'ta2': 'tb3 mirrored'}.get(c)
            out.append(f'turnaround {c} ({label}) missing' + (f' - stands in: {alt}' if alt and alt.split()[0] in have else ''))
    present = {key for key, *_ in kits}
    for key, label, b in KITS:
        if key not in present:
            q = st.get(key)
            why = 'missing' if not q else f'not usable ({q})'
            out.append(f'walk {label} ({b}°, {key}) {why}')
    for key, label, b, q in kits:
        if len(q) < 4:
            out.append(f'walk {label}: only {len(q)} frames (a full cycle needs contact/passing on both legs, 4+)')
    bs = [b for _, _, b, _ in kits]
    holes = [a for a in range(0, 181, 5) if not bs or min(abs(a - b) for b in bs) > WALK_TOL]
    if holes:
        # group into ranges
        rng, s0, prev = [], holes[0], holes[0]
        for a in holes[1:] + [None]:
            if a is None or a != prev + 5:
                rng.append(f'{s0}-{prev}°' if s0 != prev else f'{s0}°')
                s0 = a
            prev = a if a is not None else prev
        out.append('walk bearings with no kit within 50° (still + step bob): ' + ', '.join(rng))
    for n in st.get('walk_notes', []):
        out.append(n)
    return out


def coverage(setname):
    d, st, cells, have = load(setname)
    kits = kits_of(st, have)
    th = 150
    f1, f2, f3 = font(20), font(14), font(12)
    stand_h = st.get('stand_h', cells[st['stand']]['h'] if st.get('stand') in cells else 600)

    def thumb(c, mirror=False):
        im = cell_img(d, c)
        s = th / stand_h
        t = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        return ImageOps.mirror(t) if mirror else t
    rows = []
    turn = {a: (c, m) for a, c, m in st.get('turn', [])}
    if st.get('facing', 1) >= 3:
        # v3: the 16 directions the stand picker can show (nearest drawn bearing, mirrored for image-left), then the
        # 9 drawn bearings themselves
        tab = [tuple(t) for t in st.get('turn', [])]

        def nearest(a):
            return min(tab, key=lambda t: abs((a - t[0] + 180) % 360 - 180)) if tab else None
        dirs = [-22.5 * k for k in range(9)] + [22.5 * k for k in range(7, 0, -1)]    # 0 .. -180(=180) .. +22.5
        for half, name in ((dirs[:8], 'STAND 16 dirs\nfacing R (a<0)'), (dirs[8:], 'STAND 16 dirs\nfacing L (a>0)')):
            row = []
            for a in half:
                a = 180.0 if abs(a) == 180 else a + 0.0
                t = nearest(a)
                if t is None:
                    row.append((None, f'a {a:g}\n(none)', False))
                    continue
                exact = abs((a - t[0] + 180) % 360 - 180) < 0.01
                row.append((thumb(t[1], t[2]), f'a {a:g}\n{t[1]}{" M" if t[2] else ""}' + ('' if exact else '\n(nearest)'), exact))
            rows.append((name, row))
        # (Dec 1) the drawn stand cells at their REAL bearings, plus the 22.5 slots with nothing drawn within 11.25
        # (MISSING, red; the picker shows the nearest drawn one there)
        sc = sorted((float(b), c) for b, c in st.get('stand_cells', {}).items())
        items = [(b, (thumb(c), f'{c}\ndrawn {b:g}', True)) for b, c in sc]
        items += [(float(m), (None, f'slot {m}\nMISSING', False)) for m in st.get('missing', [])]
        rows.append(('drawn stand\nbearings (real)', [t for _, t in sorted(items, key=lambda t: t[0])]))
        for g, tb in sorted(st.get('pose_bearings', {}).items()):
            rows.append((f'POSE {g}\nby bearing', [(thumb(c, m), f'a {a:g}\n{c}{" M" if m else ""}', True) for a, c, m in tb]))
    else:
        # 1 turn table: the 8 bearings the hook stands a figure at
        row = []
        for a, label in ((0, 'toward'), (-45, '3/4 front R'), (-90, 'profile R'), (-135, '3/4 back R'), (180, 'away'),
                         (135, '3/4 back L'), (90, 'profile L'), (45, '3/4 front L')):
            if a in turn:
                c, m = turn[a]
                row.append((thumb(c, m), f'{label}\n{c}{" M" if m else ""}', True))
            else:
                row.append((None, f'{label}\n(none)', False))
        rows.append(('STAND (turn table)', row))
        row = [(thumb(c), f'{c}\n{label}', True) if c in have else (None, f'{c}\n{label}\nMISSING', False) for c, label in TURN_CELLS]
        rows.append(('turnaround cells', row))
    kd = {key: q for key, _, _, q in kits}
    for key, label, b in KITS:
        q = kd.get(key)
        if q:
            rows.append((f'WALK {label} {b}°\n{key}: {len(q)} fr', [(thumb(c), f'{j + 1}:{c}', True) for j, c in enumerate(q)]))
        else:
            rows.append((f'WALK {label} {b}°\n{key}', [(None, 'NO KIT', False)]))
    poses = sorted(st.get('poses', {}).items())
    if poses:
        pr = [(thumb(c), f'{k}' + (f'\n({st.get("faces", {}).get(c, "")})'), True) for k, c in poses if c in have]
        for i in range(0, len(pr), 9):
            rows.append(('POSES' if i == 0 else '', pr[i:i + 9]))
    gp = gaps(st, have, kits)
    lw, cw = 190, 125
    W = lw + cw * max(len(r) for _, r in rows) + 20
    gh = 30 + 22 * len(gp) + 20
    H = 50 + len(rows) * (th + 44) + gh
    sh = Image.new('RGB', (W, H), BG)
    dr = ImageDraw.Draw(sh)
    dr.text((10, 12), f'{setname}  coverage  ({len(have)} cells, facing v{st.get("facing", 1)}, stand {st.get("stand")})', fill=INK, font=f1)
    y = 50
    for label, row in rows:
        dr.text((10, y + 10), label, fill=INK, font=f2)
        for k, (t, cap, ok) in enumerate(row):
            x = lw + k * cw
            if t is not None:
                tt = t if t.width <= cw - 6 else t.resize((cw - 6, int(t.height * (cw - 6) / t.width)))
                sh.paste(tt, (x + (cw - tt.width) // 2, y + th - tt.height), tt)
            else:
                dr.rectangle([x + 10, y + 10, x + cw - 10, y + th - 4], outline=RED, width=2)
            dr.text((x + 4, y + th + 2), cap, fill=INK if ok else RED, font=f3)
        y += th + 44
    dr.text((10, y), 'GAPS / FLAGS' if gp else 'no gaps flagged', fill=RED if gp else OK, font=f2)
    for i, g in enumerate(gp):
        dr.text((20, y + 24 + 22 * i), '- ' + g, fill=RED, font=f2)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f'{setname}_coverage.jpg')
    sh.save(p, quality=90)
    print('coverage ->', p)
    for g in gp:
        print('   GAP', g)
    return p


# ------------------------------------------------------------------------------------------------------ walkaround
def walkaround(setname, costume, secs):
    if not costume:
        print(setname, ': no costume maps to this set in render/cards_hook.py SPRITE_SETS; skip walk-around')
        return None
    while 'blender' in subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower():
        print('another Blender is running; waiting 30 s', flush=True)            # (one Blender at a time)
        import time
        time.sleep(30)
    frames = os.path.join(OUT, f'_{setname}_walk_frames')
    shutil.rmtree(frames, ignore_errors=True)
    env = dict(os.environ, CARDS='1')
    cmd = [BLENDER, '-b', '--factory-startup', '--python', os.path.join(ROOT, 'render', 'utf8.py'),
           '--python', os.path.join(ROOT, 'render', 'cards_hook.py'),
           '--python', os.path.join(HERE, 'sprite_walkaround.py'), '--', frames, costume, str(secs)]
    r = subprocess.run(cmd, env=env, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if 'WALKAROUND done' not in r.stdout:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit('walk-around render failed')
    src_log = os.path.join(OUT, f'{costume}_walkaround.txt')          # (the Blender side names it by costume)
    if src_log != os.path.join(OUT, f'{setname}_walkaround.txt'):
        os.replace(src_log, os.path.join(OUT, f'{setname}_walkaround.txt'))
    mp4 = os.path.join(OUT, f'{setname}_walkaround.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(frames, '%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', mp4], check=True)
    if os.path.exists(os.path.join(frames, 't0000.png')):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(frames, 't%04d.png'),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', os.path.join(OUT, f'{setname}_standturn.mp4')], check=True)
        standturn_summary(setname, costume)
    shutil.rmtree(frames, ignore_errors=True)
    # summary of the log: bearing ranges per kit, and the fallbacks
    rows = [l.split() for l in open(os.path.join(OUT, f'{setname}_walkaround.txt'), encoding='utf-8').read().splitlines()[1:]]
    spans, cur = [], None
    for fr, b, side, cell, mir, *kit_fb in rows:
        kit, fb = ' '.join(kit_fb[:-1]), kit_fb[-1] == '1'
        tag = ('FALLBACK ' + cell) if fb else kit
        tag = f'{tag} {side}{" M" if mir == "1" else ""}'
        if cur and cur[0] == tag:
            cur[2] = float(b)
        else:
            cur = [tag, float(b), float(b)]
            spans.append(cur)
    summ = [f'{t}: bearing {a:.0f}->{b:.0f}' for t, a, b in spans]
    with open(os.path.join(OUT, f'{setname}_walkaround.txt'), 'a', encoding='utf-8') as f:
        f.write('\n# spans (kit side mirror: bearing range)\n' + '\n'.join('# ' + s for s in summ) + '\n')
    print('walkaround ->', mp4)
    for s in summ:
        print('   ', s)
    return mp4


def standturn_summary(setname, costume):
    """the stand-turn log: drawings in order with their bearing spans, the number of directions, fades"""
    src = os.path.join(OUT, f'{costume}_standturn.txt')
    dst = os.path.join(OUT, f'{setname}_standturn.txt')
    if src != dst and os.path.exists(src):
        os.replace(src, dst)
    rows = [l.split() for l in open(dst, encoding='utf-8').read().splitlines()[1:] if l and not l.startswith('#')]
    spans, cur = [], None
    for fr, a, cell, mir, xw in rows:
        tag = cell + (' M' if mir == '1' else '')
        if cur and cur[0] == tag:
            cur[2], cur[3] = float(a), cur[3] + 1
        else:
            cur = [tag, float(a), float(a), 1]
            spans.append(cur)
    fades = sum(1 for r in rows if float(r[4]) < 0.999)
    summ = [f'{t}: a {a:.0f}->{b:.0f} ({n} fr)' for t, a, b, n in spans]
    head = f'{len({s[0] for s in spans})} distinct drawings/directions over the turn, {len(spans) - 1} changes, {fades} cross-faded frames'
    with open(dst, 'a', encoding='utf-8') as f:
        f.write('\n# ' + head + '\n' + '\n'.join('# ' + s for s in summ) + '\n')
    print('standturn ->', os.path.join(OUT, f'{setname}_standturn.mp4'))
    print('   ', head)
    for s_ in summ:
        print('   ', s_)


if __name__ == '__main__':
    args = sys.argv[1:]
    only, secs = {'cycles', 'coverage', 'walkaround'}, 14.0
    if '--only' in args:
        i = args.index('--only')
        only = set(args[i + 1].split(','))
        del args[i:i + 2]
    if '--secs' in args:
        i = args.index('--secs')
        secs = float(args[i + 1])
        del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    for a in args:
        setname, cos = resolve(a)
        print(f'== {setname} (costume {cos})')
        if 'coverage' in only:
            coverage(setname)
        if 'cycles' in only:
            cycles(setname)
        if 'walkaround' in only:
            walkaround(setname, cos, secs)
