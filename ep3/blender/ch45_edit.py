# Ep 3 ch 4-5 (scenes/ch45_SHOTS.md): the timing table. Each VO line's length is estimated at 178 wpm (numbers counted as
# spoken), plus a lead-in before the line, the hold the picture needs after it, and 1 s of handle at each end.
# ch45.py reads SHOTS (clip length, frames) and BEATS (times its animation lands on, seconds from the clip's frame 0).
#   python ep3/blender/ch45_edit.py      prints the table
WPM = 178.0
FPS = 24
HANDLE = 1.0


def secs(words):
    return words * 60.0 / WPM


# (shot, VO line, spoken words, lead-in s, hold after s)
LINES = [
    ('cs1', 'So why keep the Philippines?  (+ the chunk title STEPPING STONES on the sky)', 5, 0.6, 2.2),
    ('cs2', "Look at the Pacific the way a ship's captain did in 1898.", 14, 0.2, 0.25),
    ('sh1', 'Steamships burned coal, so...  (transition 2: the push into the fire, the glow, the map dissolve)', 4, 0.2, 0.0),
    ('mb1', "President William McKinley decided the Filipinos weren't fit to govern themselves, and that if America "
            'left, Germany might grab the islands.', 22, 0.3, 0.4),
    ('mb2', 'German warships had spent most of that summer in Manila Bay, watching.', 12, 0.2, 1.0),
]


def _t():
    L = {k: (w, lead, hold) for k, _, w, lead, hold in LINES}
    B = {}
    # cs1: the truck right over the line and the title hold; the cut lands on a basket rising on the stage (cut on motion)
    w, lead, hold = L['cs1']
    t0 = HANDLE + lead
    B['cs1'] = dict(len=t0 + secs(w) + hold + HANDLE, vo=(t0, t0 + secs(w)), title=(t0, t0 + secs(w) + hold))
    # cs2: the crane follows one basket up the chain; at the end of the line the sailor at the port tips it (cut on the tip)
    w, lead, hold = L['cs2']
    t0 = HANDLE + lead
    tip = t0 + secs(w) - 0.25
    B['cs2'] = dict(len=tip + 0.55 + HANDLE, vo=(t0, t0 + secs(w)), tip=tip, cut=tip + 0.55)
    # sh1: the swing (pb1 -> pb2 -> pb3) lands the throw on "coal"; the push follows the coal into the door and the
    # flames flatten into the ember field (GLOW = the dissolve frame to the map), held 1 s
    w, lead, hold = L['sh1']
    t0 = HANDLE + lead
    throw = t0 + secs(2.6)
    push = (t0 - 0.4, throw + 1.75)
    flat = (push[1] - 0.35, push[1] + 0.45)
    glow = flat[1]
    B['sh1'] = dict(len=glow + 1.0 + HANDLE, vo=(t0, t0 + secs(w)), swing=(t0 - 0.55, t0 + 0.2, throw), throw=throw,
                    push=push, flat=flat, glow=glow)
    # mb1: the drift left along the rail over the whole line; "Germany" (16 words in) finds the white flagship centre
    w, lead, hold = L['mb1']
    t0 = HANDLE + lead
    B['mb1'] = dict(len=t0 + secs(w) + hold + HANDLE, vo=(t0, t0 + secs(w)), germany=t0 + secs(16))
    # mb2: the creep; the rack from the deck telescope (2 m) to the ship (600 m) lands on "watching" (the last word)
    w, lead, hold = L['mb2']
    t0 = HANDLE + lead
    watching = t0 + secs(w - 1)
    B['mb2'] = dict(len=t0 + secs(w) + hold + HANDLE, vo=(t0, t0 + secs(w)), rack=(watching - 0.5, watching + 0.7),
                    watching=watching, launch=(HANDLE - 0.5, t0 + secs(w) + 0.5))
    return B


BEATS = _t()
SHOTS = {k: round(v['len'] * FPS) for k, v in BEATS.items()}

if __name__ == '__main__':
    for k, _, w, lead, hold in LINES:
        print(f'{k}: {w:2d} words = {secs(w):4.2f} s  lead {lead}  hold {hold}')
    for k, v in BEATS.items():
        print(k, SHOTS[k], 'frames', {a: (round(b, 2) if isinstance(b, float) else tuple(round(x, 2) for x in b)) for a, b in v.items()})
