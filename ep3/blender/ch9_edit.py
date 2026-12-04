# Ep 3 ch 9 "The Siege" (scenes/ch9_BUILDSPEC.md): the timing table, read from the narration's word times
# (public/audio/ch09_the_siege.words.json in the style repo), not from a words-per-minute estimate.
# Each clip starts 1 s (24 f) before its cut-in: C0 = the chapter time of clip frame 0.
# ch9_wall.py reads SHOTS (clip length in frames) and BEATS (clip frames its animation lands on).
#   python ep3/blender/ch9_edit.py      prints the table
import json, os

FPS = 24
HANDLE = 24
WORDS = os.path.join(r'C:\15minhistorystyle\projects\American_Imperialism\ep3\public\audio', 'ch09_the_siege.words.json')

# fallback word times (from the words.json of Dec 1) in case the style repo is not mounted
_FALLBACK = {('For', 45.0): 45.92, ('Boxers', 47.0): 47.70, ('kept', 49.0): 49.34, ('trapped', 51.0): 51.32,
             ('walled', 52.0): 52.32, ('neighborhood.', 52.0): 52.60, ('Eight', 53.0): 53.36, ('soldiers', 60.0): 60.60,
             ('rescue', 61.0): 61.46, ('diplomats,', 61.0): 61.98, ('railways,', 64.0): 64.14, ('ports', 64.0): 64.819,
             ('trade.', 65.0): 65.48, ('walked', 87.0): 87.88, ('through', 88.0): 88.16, ('it.', 88.0): 88.44}
_W = None


def word(w, after, end=False):
    """the start (or end) time of the first word `w` at or after chapter time `after`"""
    global _W
    if _W is None:
        try:
            _W = json.load(open(WORDS, encoding='utf-8'))['words']
        except Exception:
            _W = []
    for x in _W:
        if x['w'] == w and x['s'] >= after:
            return x['e'] if end else x['s']
    return _FALLBACK[(w, after)]


# clip: chapter time of frame 0, length in frames, the cut-in / cut-out frames (spec section 3)
CLIPS = {
    'w1': dict(c0=42.58, n=215, cut=(24, 191)),
    'w2': dict(c0=49.54, n=138, cut=(24, 114)),
    'w3': dict(c0=59.20, n=187, cut=(24, 163), alt_cut=114),
    'w4': dict(c0=86.60, n=240, cut=(24, 192)),
}


def F(c, cam):
    return int(round((c - CLIPS[cam]['c0']) * FPS))


def _beats():
    B = {}
    B['w1'] = dict(for_=F(word('For', 45.0), 'w1'), boxers=F(word('Boxers', 47.0), 'w1') - 3, kept=F(word('kept', 49.0), 'w1'))
    B['w2'] = dict(trapped=F(word('trapped', 51.0), 'w2'), walled=F(word('walled', 52.0), 'w2'),
                   hood_end=F(word('neighborhood.', 52.0, end=True), 'w2'), eight=F(word('Eight', 53.0), 'w2'))
    B['w3'] = dict(soldiers=F(word('soldiers', 60.0), 'w3'), rescue=F(word('rescue', 61.0), 'w3'),
                   diplomats=F(word('diplomats,', 61.0), 'w3'), railways=F(word('railways,', 64.0), 'w3'),
                   ports=F(word('ports', 64.0), 'w3'), trade_end=F(word('trade.', 65.0, end=True), 'w3'))
    B['w4'] = dict(t0=24, walked=F(word('walked', 87.0), 'w4'), through=F(word('through', 88.0), 'w4'),
                   it_end=F(word('it.', 88.0, end=True), 'w4'), logo=192)
    for k in B:
        B[k]['cut'] = CLIPS[k]['cut']
    return B


BEATS = _beats()
SHOTS = {k: v['n'] for k, v in CLIPS.items()}

if __name__ == '__main__':
    for k, v in CLIPS.items():
        print(k, 'C', v['c0'], '..', round(v['c0'] + v['n'] / FPS, 2), v['n'], 'f', 'cut', v['cut'], BEATS[k])
