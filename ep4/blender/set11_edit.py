# SET 11 timings (BUILDSPEC section 4, trimmed per section 14: items 1, 3, 4, 5; item 2 skipped). 24 fps; every shot has a
# 24-frame head and tail handle, so the cut-in is local frame 24. Re-time from words.json after recording; keep the holds.
#   s11_09 is merged into s11_08 (man B stops at the door in the background at the end of 08)
#   s11_14 is s11_10's last 2.5 s held alive (s11_10 renders a 2.5 s longer tail)
#   s11_05 opens on him stopped (P1): body 2.2 s
#   s11_03b (polish r3): a 2 s insert of the door leaf opening from the chamber side, cut in before 03
#   s11_11 is 1.0 s; s11_15 (ch 10) re-cuts s11_04 local 48-115; ch 2's "We'll come back" re-cuts 2.5 s of s11_12
FPS = 24
H = 24                                    # handle frames, head and tail
BODY = {                                  # seconds on screen
    's11_01': 5.5, 's11_02': 3.0, 's11_03b': 2.0, 's11_03': 3.5, 's11_04': 4.5, 's11_05': 2.2, 's11_06': 4.0, 's11_07': 5.5,
    's11_08': 4.5, 's11_10': 5.0, 's11_11': 1.0, 's11_12': 4.0, 's11_13': 9.0, 's11_16': 8.0,
}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}          # render frames incl. handles
ORDER = ['s11_01', 's11_02', 's11_03b', 's11_03', 's11_04', 's11_05', 's11_06', 's11_07', 's11_08', 's11_10', 's11_11', 's11_12',
         's11_13', 's11_16']
# animatic: (kind, shot or seconds, label). Slugs: 2.5 s black before 01, 4 s Wilson quote before 14, 3 s ch 10 DESK +
# parchment before 16. 14 = the held tail of 10 (already inside s11_10's body).
ANIMATIC = [('slug', 2.5, 'black: footsteps'), ('shot', 's11_01'), ('shot', 's11_02'), ('shot', 's11_03b'), ('shot', 's11_03'),
            ('shot', 's11_04'), ('shot', 's11_05'), ('shot', 's11_06'), ('shot', 's11_07'), ('shot', 's11_08'),
            ('shot', 's11_10'), ('shot', 's11_11'), ('shot', 's11_12'), ('shot', 's11_13'),
            ('slug', 4.0, 'WILSON QUOTE (2D)'), ('slug', 3.0, 'ch 10: DESK card, parchment push'), ('shot', 's11_16')]
