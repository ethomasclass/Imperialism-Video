# SET 2 timings from the recorded narration (ch03_the_promise_rewritten.words.json): L1a "On May 20th ... in Havana," 46.54-50.32,
# L1b "and the Cuban flag went up." 50.52-51.80 ("up" at 51.66). The cut 01 -> 02 sits in the gap at 50.42; 01 opens 1.0 s before
# the line. The flag breaks out on "up": local frame 24 + (51.70 - 50.42) x 24 = 55. s02_03 has no narration: main gave it 4 s, the warship
# on screen for at least the last 1.5 s of the body (from frame 84).
FPS, H = 24, 24
BODY = {'s02_01': 4.875, 's02_02': 6.0, 's02_03': 4.0}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s02_01', 's02_02', 's02_03']
BREAK = 55
STILLS = {'s02_01': [24, 140], 's02_02': [40, 130], 's02_03': [26, 58, 80, 118]}
ANIMATIC = [('shot', s) for s in ORDER]
SEED = 1902
AUDIO = ('ch03_the_promise_rewritten.wav', 45.54, 6.45)      # file, start of the first body, seconds used
