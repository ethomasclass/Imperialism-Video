# Ep 3 ch 12 "He Has, We Have": the edit list on the recorded narration (spec section 3; times in seconds of
# public/audio/ch12_he_has_we_have.wav; 24 fps). Not 178 wpm: these are the measured word times.
FPS = 24
HANDLE = 1.0
# cam: (render start s on the audio clock, render frames, on-screen in s, on-screen out s)
SHOTS = {
    'door':    (11.30, 151, 12.30, 16.60),   # A1 "In 1777, with a British army closing in on Philadelphia,"
    'lower':   (15.60, 176, 16.60, 21.95),   # A2 "Americans hid the city's bells ... couldn't take them."
    'crackL':  (31.14, 245, 32.14, 39.84),   # A3 the crack's left half (T = 0 at 32.14 "That"); the right half is ch 10's
    'samar12': (None, 228, None, None),      # S1: 1 s veil head + 7 s + 1.5 s tail, after the parchment push (off the VO)
}
DESK = (21.95, 32.14)                        # the desk segment between A2 and A3 ("One was the State House bell ...")
PARCHMENT = 1.0                              # the parchment push into S1's veil (a slug in the animatic)
S1_IN = 24                                   # S1's local frame where the shot starts (after the 1 s veil handle)


def g(t):
    """seconds on the audio clock -> global frame"""
    return int(round(t * FPS))


def local_range(cam):
    """the local frames [a, b) of a shot the cut uses"""
    t0, n, a, b = SHOTS[cam]
    if t0 is None:
        return S1_IN, n
    return g(a) - g(t0), g(b) - g(t0)


if __name__ == '__main__':
    for c in SHOTS:
        a, b = local_range(c)
        print(c, 'local', a, b, 'frames', b - a, 'seconds', round((b - a) / FPS, 3))
