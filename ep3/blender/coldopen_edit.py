# Ep 3 cold open: the edit list and the bell's master clock (round 4). Plain Python; exec'd by balangiga.py and imported
# by animatic_coldopen.py.
#
# One clock for the bell from the first rope pull in bell2018 to the cut to black: G = global frame (24 fps), G 0 = the
# first frame of bell2018 (the animatic puts 2 s of black before it). The swing starts from rest at T_PULL and every
# shot samples the same swing at its own place in the edit, so phase, amplitude, rope and strikes carry across the cuts.
# The 1901 slip and breakfast run on the same clock (the wipe is a graphic match: the bell must be at the same phase in
# both eras on the wipe frame).
#
# Cuts on motion: every cut lands with the bell just before bottom dead centre moving toward local -y (toward the
# officer, the bell2018 lens and the slip lens; screen right in the crowd shot), phase ~0.46-0.48 of the swing
# (theta = A sin(2 pi phase)). The wipe frame is the swing's peak toward the lens (phase 0.75), which is also a strike.
FPS = 24
T_PULL = 1.25          # s after G 0: the rope jerks, the bell leaves rest
T_SWING = 1.3          # s, the swing period (bell.py swing, amp 38 deg, ramp 1 s)
AMP = 38.0

# shot, era, cam, render start (G of local frame 0), in, out (G, inclusive). Local frame = G - start.
EDIT = [
    ('bell2018', '2018', 'bell2018', 0, 0, 137),
    ('crowd2018', '2018', 'crowd2018', 138, 138, 262),
    ('slip_2018', '2018', 'slip', 263, 263, 334),        # 334 = the wipe frame (the mouth fills the frame)
    ('slip_1901', '1901', 'slip', 263, 335, 512),        # same move, same local frames (local 72..249)
    ('breakfast', '1901', 'breakfast', 513, 513, 661),   # 662 = a strike: the hard cut to black
]
WIPE_G = 334
BLACK_HEAD = 2 * FPS   # opening black (one strike in it: a sting before the clock; the rope pull comes in bell2018)
BLACK_TAIL = int(1.5 * FPS)
CUT_BLACK_G = 662      # first black frame after breakfast (on a strike)
# belfry_empty is off the clock (bells gone): its own move, local frames 24..263
EMPTY_SHOT = ('belfry_empty', '1901_empty', 'belfry_empty', 0, 24, 263)


def moves():
    """per (era, cam) render: (start G, number of local frames)"""
    out = {}
    for name, era, cam, st, a, b in EDIT:
        k = (era, cam)
        s0, n0 = out.get(k, (st, 0))
        out[k] = (st, max(n0, b - st + 1))
    return out


def phase(g):
    u = g / FPS - T_PULL
    return (u / T_SWING) % 1.0 if u >= 0 else None


if __name__ == '__main__':
    for name, era, cam, st, a, b in EDIT:
        print(f'{name:10s} G {a:4d}-{b:4d} ({(b - a + 1) / FPS:.2f} s) local {a - st}-{b - st}  phase in {phase(a)}  out {phase(b)}')
    print('moves', moves())
