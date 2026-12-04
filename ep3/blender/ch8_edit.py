# Ep 3 ch 8 "The War Nobody Named": the timing table (ch8_BUILDSPEC.md sections 2-3), from the recorded narration
# public/audio/ch08_the_war_nobody_named.words.json (chapter times in s). Every clip has a 24-frame head and tail handle:
# clip-local frame 24 = the cut-in. B1 and B2 share one clock ('bv', ph_town3.py CAM=ch8v): B1 = BV 0-216, B2 = BV 180-540,
# the cut on "burn" at BV 192 with a 4-frame flash-dissolve.
#   python ep3/blender/ch8_edit.py        prints the table and the edit decision list
#
# THE BREATH: the edit opens a 2.5 s silence in the chapter audio at 43.25 (before "The American answer was to"), so B1 holds
# 4.2 s on screen before "burn" (BREATH below). The testimony lines are gaps too (script/VOICE_SLOTS.md, slots 1-7; Ellis
# records the voices, the lengths here are estimates at ~2.6 words/s plus a breath; the edit slides the cuts to the real
# takes, the renders are long enough).
FPS = 24
HANDLE = 24                                                   # frames

# clip lengths (frames, handles included) and the chapter time at the cut-in (local frame 24)
SHOTS = {'a1': 262, 'a2': 300, 'bv': 541, 'b3': 144, 'c1': 403, 'c1b': 192, 'c2': 312, 'c3': 144}
IN = {'a1': 12.95, 'a2': 24.62, 'b3': 54.85, 'c1': 57.80, 'c1b': 64.30}
BV_CUT = 192                                                  # BV frame of "burn" (44.94)
BV_B1 = (0, 216)                                              # B1 render range (the dissolve needs 24 frames past the cut)
BV_B2 = (180, 540)                                            # B2 render range
BURN_T = 44.94
BREATH = 2.5                                                  # s of silence opened at BREATH_AT
BREATH_AT = 43.25
FLASH = 4                                                     # frames of flash-dissolve at the B1 / B2 cut

# beats inside clips (clip-local frames)
BEATS = {
    'a1': dict(kite=120, gust=24 + 5 * FPS, bell=24 + 4 * FPS),
    'a2': dict(rack=(94, 118), trenches=(106, 118)),          # rack lands by the end of "trenches" (28.56)
    'c2': dict(drip0=30, drip_every=48),
}

# voice slots (VOICE_SLOTS.md): chapter time of the [pause] and the estimated voice length (s) of each piece the edit
# lays in. The picture under each piece follows the spec's section 2.
SLOTS = {
    1: dict(at=28.70, parts=[('conley_1', 2.2, 'a2'), ('conley_2', 2.4, 'DESK letter')]),
    2: dict(at=57.25, parts=[('b3_hold', 0.5, 'b3'), ('rawlins_hughes', 14.0, 'DESK hearing')]),
    6: dict(at=70.18, parts=[('c1_hold', 0.6, 'c1'), ('riley_1', 3.8, 'c2'), ('riley_2', 2.2, 'DESK Riley letter')]),
    7: dict(at=82.46, parts=[('mcdonald', 2.0, 'DESK hearing'), ('c3', 3.0, 'c3')]),
}

# the edit decision list for the animatic: (picture, kind, length or audio span). 'audio' spans play the chapter WAV
# from a to b; 'gap' spans are silence (voice slots, the breath). Picture: a clip name (with its local start frame) or a
# slug ('open', 'DESK ...', 'EXPL', 'reply', 'logo').
def edl():
    L = []
    L.append(('open', 'audio', (0.0, IN['a1'])))                          # ch 8 opening lines (another scene's picture)
    L.append(('a1', 'audio', (IN['a1'], 21.86)))
    L.append(('DESK cable', 'audio', (21.86, IN['a2'])))
    L.append(('a2', 'audio', (IN['a2'], 28.70)))
    L.append(('a2', 'gap', 2.2))                                          # "They are lying everywhere." over the hats
    L.append(('DESK letter', 'gap', 2.4))                                 # "The trenches are full of them."
    L.append(('EXPL', 'audio', (28.70, BREATH_AT)))
    L.append(('bv', 'gap', BREATH))                                       # the breath: B1, the village warm
    L.append(('bv', 'audio', (BREATH_AT, BURN_T)))                        # B1 to the cut on "burn"
    L.append(('bv', 'audio', (BURN_T, IN['b3'])))                         # B2
    L.append(('b3', 'audio', (IN['b3'], 57.25)))
    L.append(('b3', 'gap', 0.5))                                          # B3 holds 12 frames into the silence
    L.append(('DESK hearing', 'gap', 14.0))                               # Rawlins / Hughes, four lines
    L.append(('DESK hearing', 'audio', (57.25, IN['c1'])))
    L.append(('c1', 'audio', (IN['c1'], IN['c1b'])))                    # (round 2: C1 wide, then C1b closer on the sentries)
    L.append(('c1b', 'audio', (IN['c1b'], 70.18)))
    L.append(('c1b', 'gap', 0.6))
    L.append(('c2', 'gap', 3.8))                                          # "This was done by throwing him ... a tank of water"
    L.append(('DESK Riley', 'gap', 2.2))                                  # "and running a stream into his mouth."
    L.append(('reply', 'audio', (70.18, 82.46)))
    L.append(('DESK hearing', 'gap', 2.0))                                # "I did; yes, sir."
    L.append(('c3', 'gap', 3.0))
    L.append(('logo', 'gap', 1.0))
    return L


def bv_at(t):
    """chapter time (on the B1/B2 side, ignoring the breath) -> BV frame"""
    return BV_CUT + (t - BURN_T) * FPS


if __name__ == '__main__':
    for k, v in SHOTS.items():
        print(k, v, 'frames', ('in %.2f' % IN[k]) if k in IN else '')
    print('BV: cut', BV_CUT, 'B1', BV_B1, 'B2', BV_B2, '; B1 on screen from BV', round(bv_at(BREATH_AT) - BREATH * FPS), '(with the breath)')
    t = 0.0
    for pic, kind, span in edl():
        d = span if kind == 'gap' else span[1] - span[0]
        print(f'{t:7.2f} {d:6.2f}  {kind:5s} {pic}')
        t += d
    print('total', round(t, 2), 's')
