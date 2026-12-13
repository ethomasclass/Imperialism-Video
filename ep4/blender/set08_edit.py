# SET 8 timings. 24 fps, 24-frame head and tail handles (cut-in = local frame 24). Timed to the recorded narration
# (ch08 words.json): "... by force." ends 19.54, SIX MONTHS LATER hold, next line 19.90; "Wilson sent troops to seize the
# port of Veracruz" inside 37.78-48.32 (s08_02 is optional cover); "Seventeen Americans ... killed too, and that summer,
# Huerta was forced out." 48.70-54.52.
FPS = 24
H = 24
BODY = {'s08_01': 4.0, 's08_02': 5.0, 's08_03': 6.2}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s08_01', 's08_02', 's08_03']
