# SET 1 timings (BUILDSPEC section 2). 24 fps; every shot has a 24-frame head and tail handle (cut-in = local frame 24).
# The storm plays without narration (sound-led); L1 "With no shortcut between the oceans ..." starts over s01_04 and its
# last words ("sixty-six days") land on the EXPL counter. Trim option: drop s01_03 (15.5 s).
FPS = 24
H = 24
BODY = {'s01_01': 6.0, 's01_02': 5.0, 's01_03': 4.5, 's01_04': 4.5}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}          # 192, 168, 156, 156 = 672 frames
ORDER = ['s01_01', 's01_02', 's01_03', 's01_04']
# the ship's clock at each shot's frame 0 (seconds): one continuous track and sea, three different moments
T0 = {'s01_01': 0.0, 's01_02': 20.0, 's01_03': 40.0, 's01_04': 80.0}
# Dec 13 (coordinator): s01_04 is DROPPED from the cut (the storm hands straight to the route map). The scene still builds it.
ANIMATIC = [('shot', 's01_01'), ('shot', 's01_02'), ('shot', 's01_03'),
            ('slug', 2.0, 'EXPL: the route round South America, 66 DAYS')]
