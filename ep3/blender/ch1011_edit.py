# Ep 3 ch 10-11: the edit list on the recorded VO (ch1011_BUILDSPEC.md section 3). Times in each chapter WAV's seconds.
# Every shot is rendered with 24 frames of handle at each end: the cut uses render frames HD .. HD + frames - 1.
FPS = 24
HD = 24
WAV = {10: 'C:/15minhistorystyle/projects/American_Imperialism/ep3/public/audio/ch10_back_to_balangiga.wav',
       11: 'C:/15minhistorystyle/projects/American_Imperialism/ep3/public/audio/ch11_the_howling_wilderness.wav'}
# (shot, chapter, render dir under the frames root (None = black), in s, out s, frames)
EDIT = [
    ('B1a', 10, 'arrive10', 15.50, 20.80, 127),
    ('B1b', 10, 'beach10', 20.80, 27.85, 169),
    ('B2', 10, 'tents10', 27.85, 35.90, 193),
    ('B3', 10, 'sweep10', 35.90, 42.00, 146),
    ('B4', 10, 'breakfast10', 42.00, 54.50, 300),
    ('B5', 10, 'forest10', 54.50, 56.95, 59),
    ('black', 10, None, 56.95, 61.95, 120),
    ('B6', 10, 'after10', 61.95, 66.45, 108),
    ('B7', 10, 'lower10', 66.45, 72.70, 150),
    ('Z1', 11, 'line', 20.90, 28.85, 191),
    ('Z2', 11, 'pass', 28.85, 37.30, 203),
    ('Z3', 11, 'dusk', 37.50, 46.40, 214),
]
# the crack's right half (ch 12's clock: T = -1.0 .. +9.2, 245 frames, no handles; T = 0 at 32.14 s of the ch 12 wav)
CRACK = ('crackR', 245)
