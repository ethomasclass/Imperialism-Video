# SET 9 timings, re-timed Dec 12 from the recorded narration (P/ep4/public/audio/ch08_morals.words.json).
# 24 fps; every shot has a 24-frame head and tail handle (cut-in = local frame 24). The recorded lines run without the
# pauses the spec assumed (L1-L3 span 63.40-72.38 = 9.0 s), so each body = its words + the air the picture needs; the
# edit opens the gaps (AIR, seconds) or trims into the handles.
#   s09_01  "Wilson sent more than ten thousand soldiers into Mexico after him,"   ch08 63.40 - 66.92  (+1.1 s lead)
#   s09_02  "with trucks and airplanes."                                            ch08 66.92 - 68.60  (+1.3 s air)
#   s09_03  "They chased Villa for eleven months." + the beat                       ch08 68.60 - 71.38  (+0.7 s air)
#   s09_04  "They never caught him." then the 1.5 s hold, then air for the hard cut ch08 71.38 - 72.38  (+3.5 s: hold 1.5 + 2.0)
FPS = 24
H = 24
BODY = {'s09_01': 5.0, 's09_02': 3.0, 's09_03': 3.5, 's09_04': 4.5}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}          # 168, 120, 132, 156 = 576 frames
ORDER = ['s09_01', 's09_02', 's09_03', 's09_04']
COVERS = {'s09_01': 'ch08 63.40-66.92 (+1.1 s lead-in air)', 's09_02': 'ch08 66.92-68.60 (+1.3 s air)', 's09_03': 'ch08 68.60-71.38 (+0.7 s air)',
          's09_04': 'ch08 71.38-72.38, then 1.5 s hold + 2.0 s air'}
DISSOLVE = 0
ANIMATIC = [('shot', 's09_01'), ('shot', 's09_02'), ('shot', 's09_03'), ('shot', 's09_04')]
