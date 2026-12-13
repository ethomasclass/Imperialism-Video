# SET 10 timings. 24 fps, 24-frame head and tail handles (cut-in = local frame 24). Timed to the recorded narration
# (ch09 words.json): "U.S. Marines landed the same day." 16.20-18.00, "The American government said Haiti needed order."
# 18.22-20.46 (s10_01), "It also worried that Germany ... new canal." 20.78-26.28 (s10_02).
FPS = 24
H = 24
BODY = {'s10_01': 5.5, 's10_02': 5.8}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s10_01', 's10_02']
