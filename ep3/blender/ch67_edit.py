# Ep 3 ch 6-7: the timing table, round 2 (ch67_BUILDSPEC section 4): timed from the recorded narration
# (public/audio/ch06_the_anti_imperialists.words.json, ch07_the_first_shot.words.json), not from a wpm estimate.
# Every clip = the live span + 24-frame handles at each end. ch67.py reads SHOTS (clip frames) and BEATS (seconds from
# the clip's frame 0, i.e. audio time - live start + HANDLE).
#   python ep3/blender/ch67_edit.py      prints the table
# Order in the cut: B1, B2 (cut to the DESK on the pass), [desk 2 s], S1 (S1+S2), [logo 1 s], S3 (S3+S4: the hold, the
# fall, black), N1 (the edit inserts a 1.4 s gap in the ch07 audio at 10.72 for the black + TWO DAYS EARLIER), N2, N3,
# N4, N5 (N5+N6 one move).
FPS = 24
HANDLE = 1.0

# shot: (audio file, live start, live end [audio s]), picture offset (the 1.4 s gap before N1 is picture time)
LIVE = {
    'b1': ('ch06', 0.00, 4.70), 'b2': ('ch06', 4.70, 10.80), 's1': ('ch06', 86.40, 95.90),
    's3': ('ch07', 0.00, 10.72), 's4a': ('ch07', 0.00, 10.72), 's4b': ('ch07', 0.00, 10.72), 'n1': ('ch07', 10.72 - 1.4, 17.22), 'n2': ('ch07', 17.22, 19.56),
    'n3': ('ch07', 19.56, 21.50), 'n4': ('ch07', 21.50, 22.72), 'n5': ('ch07', 22.72, 33.00),
}


def c(shot, audio_t):
    """audio time -> clip time of that shot (N1: the 1.4 s gap sits at its head, so its audio maps +1.4)"""
    t0 = LIVE[shot][1]
    if shot == 'n1':
        return audio_t + 1.4 - (t0 + 1.4) + HANDLE if audio_t >= 10.72 else audio_t - t0 + HANDLE
    return audio_t - t0 + HANDLE


B = {}
B['b1'] = dict(vo=(c('b1', 0.48), c('b1', 4.62)), stand=c('b1', 2.6), turnA=c('b1', 4.70) - 12 / FPS,
               speaker=(c('b1', 0.8), c('b1', 2.4), c('b1', 4.0)))
B['b2'] = dict(vo=(c('b2', 4.76), c('b2', 10.58)), cut=c('b2', 10.80))
B['s1'] = dict(vo=(c('s1', 86.50), c('s1', 91.32)), vo2=(c('s1', 92.16), c('s1', 94.94)), card=(c('s1', 89.5), c('s1', 91.6)),
               drift=c('s1', 92.0), rack=(c('s1', 92.2), c('s1', 93.3)), speak=(c('s1', 87.0), c('s1', 89.2), c('s1', 91.4)))
B['s3'] = dict(vo=(c('s3', 0.46), c('s3', 7.90)), vo2=(c('s3', 8.72), c('s3', 10.58)), tally=(c('s3', 6.0), c('s3', 7.26), c('s3', 9.2)),
               lift=c('s3', 7.95), slip=c('s3', 8.72), clear=c('s3', 9.00), swing1=c('s3', 9.75), back=c('s3', 10.20),
               cover=c('s3', 10.50), rise=(c('s3', 1.5), c('s3', 7.8)))
# round 5 (the Senate rebuilt): S3 + S4a + S4b are one 305-frame clip, each piece a CAM of its own frame range
# (senate_r5.py): S3 the roll call to 5.85 (before "fifty-seven"), S4a the tally to 8.46, S4b the gavel (lands on the
# onset of "needed", 10.26 = clip frame 270), black from frame 276
for k_ in ('s4a', 's4b'):
    B[k_] = dict(B['s3'])
B['n1'] = dict(black=(HANDLE, HANDLE + 0.6), flare=(HANDLE + 0.6, HANDLE + 1.8), vo=(HANDLE + 1.54, c('n1', 17.10)),
               shift=c('n1', 13.6), lift=c('n1', 15.4), bat=c('n1', 14.5))
B['n2'] = dict(vo=(c('n2', 17.36), c('n2', 19.52)))
B['n3'] = dict(vo=(c('n3', 19.60), c('n3', 21.32)), call=c('n3', 20.60))
B['n4'] = dict(vo=(c('n4', 21.64), c('n4', 22.62)), flash=c('n4', 22.30), cut=c('n4', 22.72))
B['n5'] = dict(vo=(c('n5', 22.90), c('n5', 25.12)), vo2=(c('n5', 25.30), c('n5', 31.62)), ripple=(c('n5', 23.14), c('n5', 25.1)),
               busy=c('n5', 27.2), thin=(c('n5', 27.2), c('n5', 31.6)), reach=c('n5', 30.1), stop=c('n5', 31.6))
SHOTS = {}
for k, (_, a, b) in LIVE.items():
    live = round((b - a) * FPS)
    SHOTS[k] = live + 2 * round(HANDLE * FPS)
    B[k]['live'] = (HANDLE, HANDLE + live / FPS)
BEATS = B

if __name__ == '__main__':
    for k in SHOTS:
        print(k, SHOTS[k], 'frames (live', SHOTS[k] - 48, ')', {a: (round(v, 2) if isinstance(v, float) else tuple(round(x, 2) for x in v)) for a, v in B[k].items()})
