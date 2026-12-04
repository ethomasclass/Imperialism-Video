# Ep 3 ch 3 (Hong Kong harbour, Manila from outside): the timing table (scenes/ch3_SHOTS.md). Each VO line's length is
# estimated at 178 wpm (numbers counted as spoken), plus a lead-in, the hold the picture needs after it, and 1 s of
# handle at each end. ch3.py reads SHOTS (clip length, frames) and BEATS (seconds from the clip's frame 0).
#   python ep3/blender/ch3_edit.py      prints the table
WPM = 178.0
FPS = 24
HANDLE = 1.0


def secs(words):
    return words * 60.0 / WPM


# (shot, VO line, spoken words, lead-in s, hold after s)
LINES = [
    ('hk1', '...and an American ship brought Aguinaldo home.', 7, 0.4, 0.9),
    ('m1', "By August, the Spanish governor in Manila, the capital, was trapped, with Aguinaldo's army around the city "
           'and American warships in the bay.', 23, 0.3, 0.4),
    ('m2', 'The governor wanted to surrender to the Americans, not to the Filipinos, who he feared would take revenge for '
           "three hundred years of Spanish rule. But Spanish honor said he couldn't give up without a fight.", 37, 0.2, 0.6),
    ('m3', 'On August 13th, American ships fired at one old fort, the Spanish fired back for show,', 16, 0.2, 0.3),
    ('m4', '...and then the Spanish raised a white flag.', 8, 0.1, 0.6),
    ('m5', 'The American commander ordered the Filipino army to stay out of the city it had surrounded.', 16, 0.3, 1.0),
]


def _t():
    L = {k: (w, lead, hold) for k, _, w, lead, hold in LINES}
    B = {}
    for k, (w, lead, hold) in L.items():
        t0 = HANDLE + lead
        B[k] = dict(len=t0 + secs(w) + hold + HANDLE, vo=(t0, t0 + secs(w)))
    w = lambda k, n: B[k]['vo'][0] + secs(n)               # the time of word n (n words already spoken)
    B['m1']['trapped'] = w('m1', 10.5)                      # "...the capital, was trapped": the parapet drops out here
    B['m2']['filipinos'] = w('m2', 11.5)                    # the arc starts off the land side on "Filipinos"
    B['m2']['honor'] = w('m2', 28.5)                        # ...and lands on the flagpole on "honor"
    B['m3']['fired'] = w('m3', 5.5)                         # the first broadside puffs on "fired"
    B['m3']['back'] = w('m3', 13.0)                         # the fort's one answering puff on "fired back"
    B['m4']['raised'] = w('m4', 4.5)                        # the white flag runs up on "raised a white flag"
    B['m5']['stay_out'] = w('m5', 8.5)                      # the rack to the Filipino soldier on "stay out"
    return B


BEATS = _t()
SHOTS = {k: round(v['len'] * FPS) for k, v in BEATS.items()}

if __name__ == '__main__':
    for k, _, w, lead, hold in LINES:
        print(f'{k}: {w:2d} words = {secs(w):4.2f} s  lead {lead}  hold {hold}')
    for k, v in BEATS.items():
        print(k, SHOTS[k], 'frames', {a: (round(b, 2) if isinstance(b, float) else tuple(round(x, 2) for x in b)) for a, b in v.items()})
