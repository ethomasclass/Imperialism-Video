# SET 6 timings (BUILDSPEC section 4). 24 fps; every shot has a 24-frame head and tail handle, so the cut-in is local
# frame 24. Re-time from words.json after recording; keep the s06_04 hold (no music).
FPS = 24
H = 24
# r2 (Dec 12), timed to words.json (chapter seconds):
#   ch 5: 01 56.88-60.04 "The canal opened on August 15th, 1914," / 02 60.04-63.64 "and the first ship through was the
#   Ancon." (ends 62.02; the last 1.6 s run into the hold) / 04 the HOLD, 8 s, wordless and no music: the editor opens about
#   9.5 s after "Ancon." / 03 62.20-67.80 (chapter audio) "Two weeks earlier, World War One ... full of the war."
#   ch 12: 05 0.00-5.90 / 06 64.70-69.40 (can leave at 68.20) "The United States ran ... 1999," / 07 68.20-73.10 "1999, when
#   a treaty signed in 1977 handed it over to Panama."
BODY = {'s06_01': 3.2, 's06_02': 3.6, 's06_03': 5.6, 's06_04': 8.0, 's06_05': 5.9, 's06_06': 4.7, 's06_07': 4.9}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s06_01', 's06_02', 's06_04', 's06_03', 's06_05', 's06_06', 's06_07']
ERA = {'s06_05': 'pm', 's06_06': '1999', 's06_07': '1999'}          # else '1914'
ANIMATIC = [('slug', 2.0, 'ch 5: 5,600 workers died (EXPL)'), ('shot', 's06_01'), ('shot', 's06_02'), ('shot', 's06_04'),
            ('shot', 's06_03'), ('slug', 2.0, 'ch 12: the question'), ('shot', 's06_05'),
            ('slug', 3.0, 'ch 12: presidents, badges, Butler, ledger'), ('shot', 's06_06'), ('shot', 's06_07')]
