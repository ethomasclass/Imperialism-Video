"""Look at the mp4 itself.  python ep4/tools/landing_strip.py <mp4> <out.jpg> <f0> <n> [step] [x0 y0 x1 y1 crop, 0-1]
Prints each step's mean absolute change (0-255) so a frozen or jumping stretch shows up as a number."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
src, out, f0, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
crop = [float(v) for v in sys.argv[6:10]] or [0, 0, 1, 1]
W, H = [int(v) for v in subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().split(',')[:2]]
raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
A = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
d = [float(np.abs(A[i + 1].astype(int) - A[i]).mean()) for i in range(len(A) - 1)]
print(f'{src}: {len(A)} frames; change per frame min {min(d):.2f} median {np.median(d):.2f} max {max(d):.2f} at f{int(np.argmax(d)) + 1}')
x0, y0, x1, y1 = int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)
cols = 4
w = 480
h = int(w * (y1 - y0) / (x1 - x0))
S = Image.new('RGB', (cols * w, -(-n // cols) * h))
for k in range(n):
    f = min(len(A) - 1, f0 + k * step)
    im = Image.fromarray(A[f][y0:y1, x0:x1]).resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), f'f{f}', fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    S.paste(im, ((k % cols) * w, (k // cols) * h))
S.save(out, quality=90)
