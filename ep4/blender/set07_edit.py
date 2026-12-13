# SET 7 timings. 24 fps, 24-frame head and tail handles (cut-in = local frame 24). Timed to the recorded narration
# (ep4/public/audio ch07 words.json): "... and Taft sent in the Marines." ends 46.0; "More than two thousand Marines and
# sailors landed." 46.50-48.60; the next line (Butler, DESK) starts 48.92, then the edit's 1.5 s+ lower-third hold.
FPS = 24
H = 24
BODY = {'s07_01': 4.4, 's07_02': 3.8, 's07_03': 6.0}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s07_01', 's07_02', 's07_03']
