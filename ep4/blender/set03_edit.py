# SET 3 timings from the recorded narration (ch04_big_stick.words.json). L1 "Colombian soldiers landed to stop the revolt." ends 61.06,
# L2 "But the American-owned railroad wouldn't carry them across Panama," 61.32-64.18, L3 "and the U.S. Navy had orders to block
# them." 64.48-66.54. s03_01 opens at 58.58 (the gap after "offshore."), s03_01 -> s03_02 cuts at 64.33. s03_03 has no narration ("Three days later" starts at 66.76: the edit needs a hold; main gave it 3 s).
FPS, H = 24, 24
BODY = {'s03_01': 5.75, 's03_02': 4.5, 's03_03': 3.0}
SHOTS = {k: int(round(v * FPS)) + 2 * H for k, v in BODY.items()}
ORDER = ['s03_01', 's03_02', 's03_03']
STILLS = {'s03_01': [26, 88, 160], 's03_02': [28, 92, 130], 's03_03': [26, 62, 84]}
ANIMATIC = [('shot', s) for s in ORDER]
SEED = 1903
AUDIO = ('ch04_big_stick.wav', 58.58, 8.10)
