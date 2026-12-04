# Ep 3 Kawit: the timing table (KAWIT_SHOTS.md). Each VO line's length is estimated at 178 wpm (numbers counted as
# spoken), plus a lead-in before the line, the hold the picture needs after it, and 1 s of handle at each end of the move.
# kawit.py reads SHOTS (clip length) and BEATS (the times its animation lands on, in seconds from the clip's frame 0).
#   python ep3/blender/kawit_edit.py      prints the table
WPM = 178.0
FPS = 24
HANDLE = 1.0


def secs(words):
    return words * 60.0 / WPM


# (shot, VO line, spoken words, lead-in s, hold after s); K2-K3 and K4-K5 are each one camera move (one clip)
LINES = [
    ('k0', 'Emilio Aguinaldo grew up in Kawit, a small town on Manila Bay...', 12, 0.0, 0.0),
    ('k1', '...and on June 12th, at his house in the town of Kawit,', 12, 0.25, 0.5),
    ('k2', '...the Philippines declared its independence.', 5, 0.3, 1.5),
    ('k3', 'The declaration borrowed words from the American one, [and it put the new country under the protection of the United States.]', 8, 0.0, 0.0),
    ('k4', 'The American Navy had been invited to the ceremony.', 9, 0.25, 0.35),
    ('k5', "It didn't come.", 3, 0.0, 1.5),
    ('k6', '...In 1962, it moved its Independence Day to June 12th, the day at Kawit, and called independence a right '
           "'not dependent upon the will and discretion of another.'", 29, 0.3, 2.0),
]
# K0 plays 3 s under the desk portrait's line (a cut-in), not the whole line
K0_CUTIN = 3.0
# K3's line is 21 words (7.1 s); the push only carries its first clause ("...from the American one", 8 words): the sun
# fills the frame there and the desk's seal takes over (TRANSITIONS.md #1), so the clip's K3 part is that clause


def _t():
    L = {k: (w, lead, hold) for k, _, w, lead, hold in LINES}
    B = {}
    # k0: locked off, 3 s + handles
    B['k0'] = dict(len=K0_CUTIN + 2 * HANDLE)
    # k1: the descent lands (drops below the fronds, eases out on the window) as the line ends on "Kawit"
    w, lead, hold = L['k1']
    t0 = HANDLE + lead
    B['k1'] = dict(len=t0 + secs(w) + hold + HANDLE, vo=(t0, t0 + secs(w)), fronds=t0 + secs(w) * 0.55,
                   land=t0 + secs(w) + hold)
    # k2-k3: one push. "declared" is the 3rd word (2 words in): the raise starts there
    w2, lead2, hold2 = L['k2']
    t0 = HANDLE + lead2
    declared = t0 + secs(2) - 0.05
    k3_0 = t0 + secs(w2) + hold2
    sun = k3_0 + secs(L['k3'][0])
    B['k2'] = dict(len=sun + HANDLE, vo=(t0, t0 + secs(w2)), declared=declared, raise_=(declared, declared + 0.25, declared + 0.5),
                   hats=(declared + 0.45, declared + 1.1), k3=(k3_0, sun), sun=sun)
    # k4-k5: the drift finds the empty bay BEFORE "It didn't come" (so we know where to look), the focus racks band ->
    # horizon across the line, then 1.5 s on the water
    w4, lead4, hold4 = L['k4']
    t0 = HANDLE + lead4
    k5_0 = t0 + secs(w4) + hold4
    k5_1 = k5_0 + secs(L['k5'][0])
    B['k4'] = dict(len=k5_1 + L['k5'][2] + HANDLE, vo=(t0, t0 + secs(w4)), find_bay=k5_0 - 0.3, rack=(k5_0 - 0.6, k5_0 + 0.6),
                   k5=(k5_0, k5_1), hold=(k5_1, k5_1 + L['k5'][2]))
    # k6: ch 15, the crane back over the whole line + 2 s
    w6, lead6, hold6 = L['k6']
    t0 = HANDLE + lead6
    B['k6'] = dict(len=t0 + secs(w6) + hold6 + HANDLE, vo=(t0, t0 + secs(w6)))
    return B


BEATS = _t()
SHOTS = {k: round(v['len'] * FPS) for k, v in BEATS.items()}       # clip length in frames
SHOTS['k3'] = SHOTS['k2']                                        # (the same clip)
SHOTS['k5'] = SHOTS['k4']

if __name__ == '__main__':
    for k, _, w, lead, hold in LINES:
        print(f'{k}: {w:2d} words = {secs(w):4.2f} s  lead {lead}  hold {hold}')
    for k, v in BEATS.items():
        print(k, SHOTS[k], 'frames', {a: (round(b, 2) if isinstance(b, float) else tuple(round(x, 2) for x in b)) for a, b in v.items()})
