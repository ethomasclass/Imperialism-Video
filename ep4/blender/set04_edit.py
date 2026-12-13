# SET 4/5 timings. 24 fps; every shot has a 24-frame head and tail handle (cut-in = local 24).
# r5 (Dec 12): re-timed to the recorded ch 5 narration (public/audio/ch05_the_ditch.words.json). CH5 = the chapter second
# each body starts on; None = a wordless shot in the music passage after "mountains." (8.2 s), before "The first enemy".
FPS = 24
H = 24
BODY = {
    's04_01': 5.5, 's04_02': 6.0, 's04_03': 5.8, 's04_04': 5.0, 's04_05': 4.0,
    's05_01': 4.7, 's05_02': 6.0, 's05_03': 7.0,
}
CH5 = {'s04_01': -2.90, 's04_03': 2.60, 's04_02': None, 's04_04': None, 's04_05': None,
       's05_01': 20.80, 's05_02': 25.50, 's05_03': 31.50}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s04_01', 's04_03', 's04_02', 's04_04', 's04_05', 's05_01', 's05_02', 's05_03']
# ('shot', name, (ch 5 audio start, end) or None for silence[, seconds used]) / ('slug', seconds, label, audio)
ANIMATIC = [('shot', 's04_01', (-2.90, 2.60)), ('shot', 's04_03', (2.60, 8.40)), ('shot', 's04_02', None, 5.0),
            ('slug', 3.2, 'DESK: TR at the steam shovel', None), ('shot', 's04_04', None), ('shot', 's04_05', None),
            ('slug', 7.24, 'DESK: mosquito', (8.40, 15.64)), ('slug', 5.16, 'EXPL: island workers', (15.64, 20.80)),
            ('shot', 's05_01', (20.80, 25.50)), ('shot', 's05_02', (25.50, 31.50)), ('shot', 's05_03', (31.50, 34.16))]
