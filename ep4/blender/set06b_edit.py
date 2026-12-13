# SET 6b timings, re-timed Dec 12 from the recorded narration (P/ep4/public/audio/ch06_the_police.words.json).
# 24 fps; every shot has a 24-frame head and tail handle (cut-in = local frame 24).
#   s6b_01  no narration (the edit opens 5.0 s of air before "Roosevelt's big stick" at 57.12)
#   s6b_02  L1 "Roosevelt's big stick was real ... showed it to the world."            ch06 57.12 - 62.54
#   s6b_03  L2 "Sixteen American battleships ... known as the Great White Fleet."      ch06 62.54 - 69.78
#   s6b_04  L4 "To reach the Pacific ... just like the Oregon. There was still no canal."  ch06 69.78 - 76.80
# (the recorded script has no Japan sentence; "Years later, Roosevelt wrote ..." at 76.80 belongs to the next piece)
FPS = 24
H = 24
BODY = {'s6b_01': 5.0, 's6b_02': 5.42, 's6b_03': 7.25, 's6b_04': 7.0}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}          # 168, 178, 222, 216 = 784 frames
ORDER = ['s6b_01', 's6b_02', 's6b_03', 's6b_04']
COVERS = {'s6b_01': 'air (no VO), before ch06 57.12', 's6b_02': 'ch06 57.12-62.54', 's6b_03': 'ch06 62.54-69.78', 's6b_04': 'ch06 69.78-76.80'}
DISSOLVE = 20                                   # frames, s6b_03 -> s6b_04 (inside the handles)
ANIMATIC = [('shot', 's6b_01'), ('shot', 's6b_02'), ('shot', 's6b_03'), ('shot', 's6b_04')]
