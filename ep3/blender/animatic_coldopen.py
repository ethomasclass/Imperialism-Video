# Ep 3 cold open: encode the shot previews and string the rough animatic (plain Python + numpy + PIL + ffmpeg).
#   python ep3/blender/animatic_coldopen.py [cuts]
# Round 4: the cut points come from the edit list (coldopen_edit.py: shot in/out in global frames on the bell's master
# clock), the same list the renders use. Never reads or writes D: (the USB SSD is damaged).
#   COLDOPEN_FRAMES  frames root: <root>/<ERA>_<CAM>/0000.png ... (balangiga.py MODE=move, 50 %)
#                    default tests/ep3_preview/balangiga/r4/frames
#   COLDOPEN_OUT     where the mp4s go; default C:/15minhistory_renders/ep3/previews/coldopen
#   COLDOPEN_TAG     suffix for the file names (e.g. _r4)
# Out: <shot><tag>.mp4 per edit entry (only the frames the edit uses) and coldopen_animatic<tag>.mp4: black 2 s (one
# strike) + bell2018 + crowd2018 + slip 2018 (to the wipe) + slip 1901 + breakfast + hard cut to black on a strike
# (1.5 s ring-out) + belfry_empty. The strikes are the master clock's (each shot's strikes.txt 'global' line) as a
# synthetic bell tone. With 'cuts' it also writes cuts<tag>.jpg: for each join the last 3 frames out and the first 3 in.
import os, sys, subprocess, ast, shutil, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'coldopen_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('COLDOPEN_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'balangiga', 'r4', 'frames'))
D = os.environ.get('COLDOPEN_OUT', 'C:/15minhistory_renders/ep3/previews/coldopen')
TAG = os.environ.get('COLDOPEN_TAG', '')
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS = ED['FPS']


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def sub(era, cam):
    return f'{era}_{cam}'


def frame_path(era, cam, f):
    return os.path.join(FR, sub(era, cam), f'{f:04d}.png')


def global_strikes():
    hits = set()
    for name, era, cam, st, a, b in ED['EDIT']:
        p = os.path.join(FR, sub(era, cam), 'strikes.txt')
        if os.path.exists(p):
            ls = open(p).read().splitlines()
            if len(ls) >= 4:
                hits |= {s[0] for s in ast.literal_eval(ls[3])}
    return sorted(hits)


def encode_list(paths, out, wav=None):
    tmp = out + '_frames'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for k, src in enumerate(paths):
        shutil.copyfile(src, os.path.join(tmp, f'{k:05d}.png'))
    args = ['-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png')]
    if wav:
        args += ['-i', wav, '-c:a', 'aac', '-b:a', '160k', '-shortest']
    ff(*args, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', out)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    # 1. each edit entry as its own mp4 (the frames the edit uses)
    for name, era, cam, st, a, b in ED['EDIT'] + [ED['EMPTY_SHOT']]:
        ps = [frame_path(era, cam, g - st) for g in range(a, b + 1)]
        if all(os.path.exists(p) for p in ps):
            encode_list(ps, os.path.join(D, name + TAG + '.mp4'))
            print('mp4', name, len(ps), 'frames')
        else:
            print('missing frames for', name, sum(not os.path.exists(p) for p in ps))
    # 2. the animatic
    black = os.path.join(D, '_black.png')
    ff('-f', 'lavfi', '-i', 'color=c=black:s=960x540', '-frames:v', '1', black)
    seq, hits = [black] * ED['BLACK_HEAD'], [3]
    off = ED['BLACK_HEAD']                                    # animatic frame of G 0
    for name, era, cam, st, a, b in ED['EDIT']:
        seq += [frame_path(era, cam, g - st) for g in range(a, b + 1)]
    seq += [black] * ED['BLACK_TAIL']
    g_end = ED['CUT_BLACK_G']
    hits += [off + g for g in global_strikes() if g <= g_end]
    hits.append(off + g_end)                                  # the strike on the cut to black (outside every render's range)
    nm, era, cam, st, a, b = ED['EMPTY_SHOT']
    seq += [frame_path(era, cam, f) for f in range(a, b + 1)]
    total = len(seq)
    sr = 48000
    n = int(total / FPS * sr) + sr * 2
    au = np.zeros(n)
    t = np.arange(int(sr * 3.0)) / sr
    partials = [(1.0, 1.0, 2.6), (2.0, 0.55, 1.6), (2.4, 0.42, 1.2), (3.0, 0.3, 0.9), (4.2, 0.22, 0.6), (5.4, 0.12, 0.4)]
    tone = sum(g * np.sin(2 * np.pi * 330.0 * r * t) * np.exp(-t / dcy) for r, g, dcy in partials)
    tone *= np.minimum(1.0, t / 0.003)
    tone /= np.abs(tone).max()
    for h in sorted(set(hits)):
        i = int(h / FPS * sr)
        seg = tone[:n - i]
        au[i:i + len(seg)] += 0.5 * seg
    au = au[:int(total / FPS * sr)]
    au /= max(1.0, np.abs(au).max() / 0.8)
    wav = os.path.join(D, '_strikes.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((au * 32767).astype(np.int16).tobytes())
    if all(os.path.exists(p) for p in seq):
        out = os.path.join(D, 'coldopen_animatic' + TAG + '.mp4')
        encode_list(seq, out, wav)
        print('animatic', out, total, 'frames', round(total / FPS, 2), 's; strikes at animatic frames', sorted(set(hits)))
    else:
        print('animatic skipped: missing', sum(not os.path.exists(p) for p in seq), 'frames')
    os.remove(black)
    os.remove(wav)
    # 3. the cut pair strips
    if 'cuts' in sys.argv[1:]:
        from PIL import Image, ImageDraw
        joins, E = [], ED['EDIT']
        for i in range(len(E) - 1):
            n0, e0, c0, s0, a0, b0 = E[i]
            n1, e1, c1, s1, a1, b1 = E[i + 1]
            joins.append((f'{n0} -> {n1} (G {b0}|{a1}, phase out {ED["phase"](b0):.2f} in {ED["phase"](a1):.2f})',
                          [frame_path(e0, c0, g - s0) for g in range(b0 - 2, b0 + 1)] + [frame_path(e1, c1, g - s1) for g in range(a1, a1 + 3)]))
        tw, th = 320, 180
        M = Image.new('RGB', (6 * (tw + 4) + 30, len(joins) * (th + 24) + 6), (25, 25, 25))
        d = ImageDraw.Draw(M)
        for j, (lab, ps) in enumerate(joins):
            y = 6 + j * (th + 24)
            d.text((6, y), lab, fill=(235, 235, 235))
            for k, p in enumerate(ps):
                x = 6 + k * (tw + 4) + (24 if k >= 3 else 0)
                M.paste(Image.open(p).convert('RGB').resize((tw, th)), (x, y + 16))
            d.line([(6 + 3 * (tw + 4) + 10, y + 16), (6 + 3 * (tw + 4) + 10, y + 16 + th)], fill=(255, 60, 60), width=3)
        p = os.path.join(D, 'cuts' + TAG + '.jpg')
        M.save(p, quality=88)
        print('cuts', p)
