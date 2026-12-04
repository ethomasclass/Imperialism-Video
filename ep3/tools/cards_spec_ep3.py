# Which figure of each Ep 3 Flow sheet becomes which card cell (left to right; None = not used). Read off
# ep3/cards_scan/_<id>.png and leg crops at full size (Nov 29). Cell names follow the playbook: ta1-3 / tb1-3
# turnaround, wa 3/4 front walk, ea profile walk, ha 3/4 back walk, fa back walk, ga front walk, pa/pb/pc/pd poses.
#
# Walk frames are CLASSIFIED, not assumed (Flow's KEYS / IN-BETWEENS layout was not obeyed). Leg read: the near leg
# (the figure's right, for every kit heading image-right) is drawn lighter; us_c9's near legging shows the laces.
#   C_n = contact, near leg forward   C_f = contact, far leg forward
#   P_ns = passing on the near leg (far leg swinging)   P_fs = passing on the far leg (near leg swinging)
# Cells are numbered in cycle order, so set.json's walk lists are the cycle.
#   '_mirror' {new: source}  a cell made by mirroring (front/back walks drawn with one leg forward every time)
#   '_ref'    {code: [i]}    pose-sheet figures that stand upright (used to normalise the sheet's height)
#   '_faces'  as in Ep 2: cells drawn facing another way than the convention
# Facing v3 (Dec 1; FACINGS_V3.md, NOTES_sprites.md "Facing v3"): standing turnaround sheets T1-T3 at 22.5-degree
# steps make cells named by their drawn bearing (0 = facing the lens, 90 = profile facing image-right, 180 = back):
#   T1 -> s000 s022 s045   T2 -> s067 s090 s112   T3 -> s135 s157 s180      ('T1': None takes these names)
# Walk sheets and names are as before (G1 ga, W1 wa, E1 ea, H1 ha, F1 fa; leg_swap / '_mirror' for frames 4-6).
#   '_bearings' {pose cell: drawn bearing}  each pose group (pa, pb ...) gets a nearest-bearing table in set.json
#   '_facing': 3   force v3 (implied by any T-sheet cell)      '_srcdir'  sheets from another folder (synthetic sets)
SPEC = {
    'us_c9': {
        'A1': ['ta1', 'ta2', 'ta3'],                       # front, 3/4 front right, profile right
        'A2': ['tb1', 'tb2', None, 'tb3'],                 # 3/4 back R, back, back again (dup), 3/4 front (turned RIGHT)
        # 3/4 front (Nov 29, later): W1pg, drawn with the PG_q_front_a pose guide: contact (near leg forward), down,
        # passing on the near leg; the far leg is clearly darker with no laces, so leg_swap.py makes the other half.
        # The first W1k/W2i sheets (both leggings laced, same tone, no C_f) are retired; their cells are in _preswap/.
        'W1pg': ['wa1', 'wa2', 'wa3'],
        # profile: E1k = C_n, P_ns, C_n; E2i = C_n, P_ns, crouch (dropped). Near leg forward at EVERY contact: the
        # cycle alternates contact / passing but not the legs (needs Flow: C_f and P_fs frames)
        'E1k': ['ea1', 'ea2', None],
        'E2i': ['ea3', 'ea4', None],
        # 3/4 back: H1k = C_f, P_fs, C_f; H2i = C_f, P_ns, C_f. No C_n drawn. cycle C_f > P_fs > (C_n missing) > P_ns
        'H1k': ['ha1', 'ha2', None],
        'H2i': [None, 'ha3', None],
        # back: F1 = right toe-off, left toe-off, right toe-off; fa4 = fa3 mirrored (left)
        'F1': ['fa1', 'fa2', 'fa3'],
        # front: G1k = C (image-left leg fwd, hand at thigh), P (image-right support), C (left fwd again);
        # G2i = P (left support), P (left support), P (right support). Cycle C_L > P_L > C_R (mirror) > P_R
        'G1k': ['ga1', 'ga4', None],
        'G2i': ['ga2', None, None],
        'P1': ['pa1', 'pa2', 'pa3'],                       # seated: eating (3/4 back R), drinking (profile R), reading (back)
        'P2': ['pb1', 'pb2', 'pb3'],                       # seated look-up (3/4 back R): cup at lips, cup lowered, head up
        'P3': ['pc1', 'pc2', 'pc3'],                       # standing: cup (front... 3/4), plate (profile R), stretching (3/4 back)
        'P4': ['pd1', 'pd2', 'pd3'],                       # hauling a rope: front, profile R, back
        '_legswap': {   # ep3/tools/leg_swap.py kits: cell -> (sheet, figure index, options); the opposite-leg frames
            'ea5': ('E2i', 0, {}),                          # C_f   <- swap(E2i #1 C_n)
            'ea6': ('E1k', 1, {'cross': True, 'arms': False}),  # P_fs <- swap(E1k #2 = ea2, P_ns), swinging thigh in front;
                                                            # arms kept: the near forearm lies over the hip, darkened it reads as a stray dark arm
            'wa4': ('W1pg', 0, {}),                         # C_f    <- swap(W1pg #1 C_n)
            'wa5': ('W1pg', 1, {}),                         # down on the far leg <- swap(W1pg #2)
            'wa6': ('W1pg', 2, {'cross': True}),            # P_fs   <- swap(W1pg #3 P_ns)
            'ha4': ('H1k', 2, {}),                          # C_n   <- swap(H1k #3 C_f), laces moved to the near leg
        },
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea5', 'ea6'],
                   'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],
                   'walk_away34': ['ha1', 'ha2', 'ha4', 'ha3']},
        '_mirror': {'ga3': 'ga1', 'fa4': 'fa3', 'pq4': 'pq1', 'pq5': 'pq2', 'pq6': 'pq3'},
        # (Dec 1, ch 10-11) guard / sentry poses: P5 rifle at order arms 0, 45, 90 (+ a dup 90 and a 90 facing LEFT,
        # dropped); P6 the same ~140, 180, ~15; P7 rope pull overhead ~140, 180, ~35 (completes P4's 0/90/180; the
        # drawn rope is erased into pf*n.png by officer_rope_cells.py, fists in set.json 'fist'); P8 sentry checking a
        # pass, rifle slung: 0, 45, 90 (+ a 90 facing LEFT, dropped)
        'P5': ['pe1', 'pe2', 'pe3', None, None],
        'P6': ['pe4', 'pe5', 'pe6'],
        'P7': ['pf1', 'pf2', 'pf3'],
        'P8': ['pg1', 'pg2', 'pg3', None],
        # (Dec 2, round 4, ch 8) seated, lowering a cup, three states (cup at the mouth > at the chest > on the knee):
        # ph at 90 (P_sit_cup), pi at 45 (P_sit_cup45; pi1 was drawn ~80, not 45). No seat drawn. Scaled to the hat brim
        # of pa2 (the reference crop): x1.02 / x1.04 ('_bodyh' = 673.5 / k)
        'P_sit_cup_r4': ['ph1', 'ph2', 'ph3'],
        'P_sit_cup45_r4': ['pi1', 'pi2', 'pi3'],
        '_bodyh': {**{f'ph{i}': 660 for i in (1, 2, 3)}, **{f'pi{i}': 648 for i in (1, 2, 3)},
                   **{f'pp{i}': 623 for i in (1, 2, 3)}, **{f'pq{i}': 623 for i in (1, 2, 3)}},   # (r6)
        # (Dec 2, round 5, ch 10-11 section 9; log TOPUPS_R5_LOG.md) PF2b the rope pay-out second phase, fists one above
        # the other overhead, knees bent: ~20, ~150, 180 (pj; drawn rope above the upper fist erased into pj*n.png). BELLb
        # kneeling on the right knee, palms forward at chest height, head bowed: 0, ~60, ~110 (pk; the default sheet
        # scale puts the kneel at 0.74 of standing). WATCH rifle slung: hands on hips ~160 / 180 (pl), arms crossed 180
        # (pm). HB the pass hand-back, right arm out at chest height: ~80 paper / empty (pn1 / pn2), ~40 paper / ~45 empty
        # (po1 / po2); set.json 'hand' = the fingertip point per cell. Hat brims at 673 px match tb1 / tb2 / pe4 / pe5
        # (WATCH) and ta2 / ta3 / pg2 / pg3 (HB): no head fix (the set's front measures 7.32)
        'PF2b_r5': ['pj1', 'pj2', 'pj3'],
        'BELLb_r5': ['pk1', 'pk2', 'pk3'],
        'WATCH_r5': ['pl1', 'pl2', 'pm1'],
        'HB_r5': ['pn1', 'po1', 'pn2', 'po2'],
        # hand points, cell px (x, y down), read off the cut cells: paper cells [paper centre, fingers], empty cells
        # [fingertips]. The card is anchored at the cell's bottom centre
        # (Dec 2, round 6, ch 9; log TOPUPS_R6_LOG.md) the rifle-SLUNG march, kept as p groups so the scenes' ea / fa kits
        # stay as they are: E1r marching profile 90 (pp1-3 contact / down / passing; pp4-6 by leg_guide), F1r walking
        # away 180 (pq1-3; pq4-6 mirrored: the slung rifle changes shoulder on the mirrored half, as the set's fa does).
        # Read through '_src' under P codes so the E/F sheets don't join the set's default pose scale; one sheet scale
        # each by '_bodyh' (the sheet's median standing height). Hat crowns / brims at 673 px match ta3 / ea1 (E1r) and
        # fa1 / tb2 (F1r): no head fix
        'PE1r_r6': ['pp1', 'pp2', 'pp3'],
        'PF1r_r6': ['pq1', 'pq2', 'pq3'],
        '_src': {'PE1r_r6': 'us_c9_E1r_r6', 'PF1r_r6': 'us_c9_F1r_r6'},
        '_hand': {"pn1": [[326, 156], [300, 176]], "pn2": [[309, 178]], "po1": [[267, 158], [247, 178]], "po2": [[245, 180]]},
        '_despill': ['pj', 'pk', 'pl', 'pm', 'pn', 'po'],                # (r5 cells: the key's green between the fingers)
        '_rope': ['pf1', 'pf2', 'pf3', 'pj1', 'pj2', 'pj3'],
        '_bearings': {'pj1': 20, 'pj2': 150, 'pj3': 180, 'pk1': 0, 'pk2': 60, 'pk3': 110, 'pl1': 160, 'pl2': 180,
                      'pm1': 180, 'pn1': 80, 'pn2': 80, 'po1': 40, 'po2': 45,
                      'pe1': 0, 'pe2': 45, 'pe3': 90, 'pe4': 140, 'pe5': 180, 'pe6': 15, 'pf1': 140, 'pf2': 180, 'pf3': 35,
                      'pg1': 0, 'pg2': 45, 'pg3': 90, 'ph1': 90, 'ph2': 90, 'ph3': 90, 'pi1': 45, 'pi2': 45, 'pi3': 45,
                      **{f'pp{i}': 90 for i in range(1, 7)}, **{f'pq{i}': 180 for i in range(1, 7)}},
        '_ref': {'P3': [0, 1], 'P4': [0], 'P5': [0, 1, 2], 'P6': [0, 1, 2], 'P8': [0, 1, 2], 'WATCH_r5': [0, 1, 2],
                 'HB_r5': [0, 1, 2, 3]},
        '_seated': 'pa1',
        '_notes': ['walk 3/4 front (wa): W1pg sheet (contact, down, passing on the near leg) + leg-swap wa4-6 (the far-leg half): 6 frames, legs alternate',
                   'walk profile (ea): ea5/ea6 = leg-swap of E2i #1 / E1k #2 (far leg forward / passing on the far leg): legs alternate; ea5 arms swapped too',
                   'walk 3/4 back (ha): ha4 = leg-swap of H1k #3 (near leg forward, laces moved): 4 frames, legs alternate',
                   'walk front (ga3) and back (fa4): opposite-leg frames made by mirroring',
                   'round 4: seated cup states ph1-3 (90) and pi1-3 (45; pi1 drawn ~80): mouth > chest > knee',
                   'round 5: pj rope pay-out 2nd phase (20 / 150 / 180; pj*n rope erased); pk kneeling, palms forward (0 / 60 / 110); pl watching, hands on hips (160 / 180), pm arms crossed (180), rifle slung with no strap drawn on pl2 / pm1; pn / po pass hand-back: pn1 paper / pn2 empty at ~80, po1 paper ~40 / po2 empty ~45 (set.json hand)',
                   'round 6: rifle-slung march (p groups; the ea / fa kits unchanged): pp1-6 profile 90 (4-6 repaint the other leg), pq1-6 walking away 180 (4-6 mirrored: the rifle changes shoulder there)'],
        '_faces': {'tb3': 'right', 'pa3': 'back', 'pc1': 'front', 'pd1': 'front', 'pd3': 'back',
                   'pe1': 'front', 'pe5': 'back', 'pf2': 'back', 'pg1': 'front',
                   'pj3': 'back', 'pk1': 'front', 'pl2': 'back', 'pm1': 'back',
                   **{f'pq{i}': 'back' for i in range(1, 7)}},
    },
    'officer18': {
        'A1': ['tb1', 'tb2', 'tb3'],                       # Flow swapped the halves: 3/4 back R, back, 3/4 front LEFT
        'A2': ['ta1', None, 'ta2', 'ta3'],                 # front, slight 3/4 (dup), 3/4 front right, profile right
        # 3/4 front: W1k = C_n, P_ns, C_n; W2i = P_ns, C_n, C_n. Near leg forward at every contact
        'W1k': ['wa1', 'wa2', None],
        'W2i': ['wa4', 'wa3', None],
        # profile: E1k = C_n, P_ns, C_n; E2i = P_ns, C_n, C_n. Same: near leg forward at every contact
        'E1k': ['ea1', 'ea2', None],
        'E2i': ['ea4', 'ea3', None],
        # 3/4 back: H1k = C_f, P_fs, C_f; H2i = P_ns, C_f, C_f. cycle C_f > P_fs > (C_n missing) > P_ns
        'H1k': ['ha1', 'ha2', None],
        'H2i': ['ha3', None, None],
        # back: F1 = left toe-off, left passing, right toe-off (body turned a little: dropped); mirrored pair
        'F1': ['fa1', 'fa2', None],
        # front: G1 = C (image-right leg fwd), P (right support), down frame turned 3/4 (dropped); mirrored pair
        'G1': ['ga1', 'ga2', None],
        'P1': ['pa1', 'pa2', 'pa3'],                       # bell rope, 3/4 back R: reach, pull, let go
        'P2': ['pb1', 'pb2', 'pb3'],                       # bell rope, profile R: reach, pull, let go
        'P3': ['pc1', 'pc2', 'pc3', 'pc4'],                # attention front, attention 3/4 front R, applauding 3/4 back R, hands behind back
        '_legswap': {   # ep3/tools/leg_swap.py kits: cell -> (sheet, figure index, options); the opposite-leg frames
            'ea5': ('E2i', 1, {}),                          # C_f   <- swap(E2i #2 C_n)
            'ea6': ('E2i', 0, {'cross': True}),             # P_fs  <- swap(E2i #1 P_ns)
            'wa5': ('W2i', 1, {}),                          # C_f   <- swap(W2i #2 C_n)
            'wa6': ('W2i', 0, {'cross': True}),             # P_fs  <- swap(W2i #1 P_ns)
            'ha4': ('H1k', 2, {}),                          # C_n   <- swap(H1k #3 C_f)
        },
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea5', 'ea6'],
                   'walk': ['wa1', 'wa2', 'wa5', 'wa6'],
                   'walk_away34': ['ha1', 'ha2', 'ha4', 'ha3']},
        '_mirror': {'ga3': 'ga1', 'ga4': 'ga2', 'fa3': 'fa1', 'fa4': 'fa2'},
        '_ref': {'P3': [0, 1, 3]},
        '_notes': ['walk 3/4 front (wa): wa5/wa6 = leg_swap of W2i #2 / W2i #1 (far leg forward / passing on the far leg): legs alternate',
                   'walk profile (ea): ea5/ea6 = leg_swap of E2i #2 / E2i #1: legs alternate',
                   'walk 3/4 back (ha): ha4 = leg_swap of H1k #3 (near leg forward): 4 frames, legs alternate',
                   'walk front (ga3-4) and back (fa3-4): opposite-leg frames made by mirroring; G1 frame 3 and F1 frame 3 dropped (turned)',
                   'turnaround: Flow swapped A1/A2 halves (A1 = backs); tb3 is a true 3/4 front LEFT'],
        '_faces': {'pc1': 'front', 'pc4': 'back'},
    },
    # Ep 3 #2: a Filipino man at the 2018 bell return (cap, pale polo, jeans, flip-flops). Sheets Nov 29.
    'ph18_man': {
        'A1': ['ta1', 'ta2', 'ta3'],                       # front, 3/4 front right, profile right
        'A2': ['tb1', 'tb2', 'tb3'],                       # 3/4 back R (head turned right), back, 3/4 front LEFT (a true tb3)
        # Walks classified with leg_swap's split (the far leg is drawn ~20 L darker in every walk frame). Each walk is
        # six frames: C_n, down on the near leg, P_ns | C_f, down on the far leg, P_fs; three from Flow, three swapped.
        # profile: E1k = C_f (tones close, unsure), P_ns (far foot kicked up behind), C_f; E2i = P_ns, P_ns, down_n
        'E1k': [None, None, 'ea4'],
        'E2i': [None, 'ea3', 'ea2'],
        # 3/4 front: W1k = C_n, P_ns, C_n; W2i = down_n (feet close), P_ns, P_ns, P_ns. Near leg forward throughout
        # (W1k #2 is turned nearly to profile: P_ns comes from W2i #3 instead)
        'W1k': ['wa1', None, None],
        'W2i': ['wa2', None, 'wa3', None],
        # 3/4 back: H1k = C_f, P_ns, C_f; H2i = down_f (short stride, far foot ahead), P_ns, C_f
        'H1k': [None, 'ha3', 'ha4'],
        'H2i': ['ha5', None, None],
        # back: F1 = image-right foot raised in all three (toe-off, passing, toe-off); fa4-6 mirrored
        'F1': ['fa1', 'fa2', 'fa3'],
        # front: G1 #1 C (image-right leg forward, body turned 3/4 left), #2 P (image-left support, square on),
        # #3 C (image-left leg forward, turned 3/4 right; drawn 5 % short, rescaled). Cycle #3 > #2 > #1 > mirror(#2)
        'G1': ['ga3', 'ga2', 'ga1'],
        'P1': ['pa1', 'pa2', 'pa3'],                       # filming with a phone held up: back, 3/4 back R, 3/4 front R
        'P2': ['pb1', 'pb2', 'pb3'],                       # seated (no seat drawn) back, seated applauding 3/4 back R, reaching out to touch 3/4 back R
        '_legswap': {
            'ea1': ('E1k', 2, {}),                          # C_n    <- swap(E1k #3 C_f)
            'ea5': ('E2i', 2, {}),                          # down_f <- swap(E2i #3 down_n)
            'ea6': ('E2i', 1, {'cross': True}),             # P_fs   <- swap(E2i #2 P_ns)
            'wa4': ('W1k', 0, {}),                          # C_f    <- swap(W1k #1 C_n)
            'wa5': ('W2i', 0, {}),                          # down_f <- swap(W2i #1 down_n)
            'wa6': ('W2i', 2, {'cross': True}),             # P_fs   <- swap(W2i #3 P_ns)
            'ha1': ('H1k', 2, {}),                          # C_n    <- swap(H1k #3 C_f)
            'ha2': ('H2i', 0, {}),                          # down_n <- swap(H2i #1 down_f)
            'ha6': ('H1k', 1, {'cross': True}),             # P_fs   <- swap(H1k #2 P_ns)
        },
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'],
                   'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],
                   'walk_away34': ['ha1', 'ha2', 'ha3', 'ha4', 'ha5', 'ha6'],
                   'walk_away': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5', 'fa6'],
                   'walk_toward': ['ga1', 'ga2', 'ga3', 'ga4']},
        '_mirror': {'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3', 'ga4': 'ga2'},
        '_ref': {'P1': [0, 1, 2], 'P2': [2]},
        '_notes': ['walks ea / wa / ha: 6 frames each, 3 from Flow + 3 by leg_swap (far leg drawn darker in every frame)',
                   'walk back (fa4-6): F1 mirrored; walk front (ga): G1 #1/#3 turned 3/4 either way, ga4 = mirror(G1 #2)'],
        '_faces': {'pa1': 'back', 'pb1': 'back'},
    },
    # Ep 3 #2: a Filipino woman at the 2018 bell return (white embroidered blouse, navy skirt, bare legs, beige sandals)
    'ph18_woman': {
        'A': ['tb1', 'tb2', 'tb3'],                        # 3/4 back R, back, 3/4 front (turned right) - all with a handbag
        'A_2': ['ta1', 'ta2', None, 'ta3'],                # front, 3/4 front R, 3/4 back-ish profile (dup, dropped), profile R - handbag
        # Bare legs: leg_swap PROFILES ph18_woman (E), _w (W1 #1), _w2 (W1 #2-3, far leg only a little darker), _h (H1)
        # profile: E1pg = C_n, down_n, P_ns (the far leg drawn dark down to the sandal); ea4-6 = leg_swap
        'E1pg': ['ea1', 'ea2', 'ea3'],
        # 3/4 front: W1 = C_n (far arm and leg dark), down_n, P_ns (far leg only a little darker); wa4-6 = leg_swap
        'W1': ['wa1', 'wa2', 'wa3'],
        # 3/4 back: H1 = C_f, down (both legs the same tone), P_ns. The down frame is swapped both ways (near given)
        'H1': ['ha4', None, 'ha3'],
        'F1': ['fa1', 'fa2', 'fa3'],
        'G1': ['ga1', 'ga2', 'ga3'],
        'P1': ['pa1', 'pa2', 'pa3'],                       # phone held up filming: front, 3/4 back R, back
        'P2': ['pb1', 'pb2', 'pb3'],                       # applauding: front, 3/4 back R, back
        'P3': ['pc1', 'pc2', None, 'pc3'],                 # hand on chest front; seated on a blue plastic chair front (2nd = spare); reaching to touch 3/4 back R
        '_legswap': {
            'ea4': ('E1pg', 0, {}),                         # C_f    <- swap(E1pg #1 C_n)
            'ea5': ('E1pg', 1, {}),                         # down_f <- swap(E1pg #2)
            'ea6': ('E1pg', 2, {'cross': True}),            # P_fs   <- swap(E1pg #3 P_ns), the light thigh repainted in front
            'wa4': ('W1', 0, {'profile': 'ph18_woman_w'}),
            'wa5': ('W1', 1, {'profile': 'ph18_woman_w2'}),
            'wa6': ('W1', 2, {'profile': 'ph18_woman_w2'}),
            'ha1': ('H1', 0, {'profile': 'ph18_woman_h'}),  # C_n    <- swap(H1 #1 C_f)
            'ha2': ('H1', 1, {'profile': 'ph18_woman_h', 'near': 'left'}),   # down_n: the rear (left) leg darkened
            'ha5': ('H1', 1, {'profile': 'ph18_woman_h', 'near': 'right'}),  # down_f: the forward (right) leg darkened
            'ha6': ('H1', 2, {'profile': 'ph18_woman_h'}),  # P_fs   <- swap(H1 #3 P_ns)
        },
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'],
                   'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],
                   'walk_away34': ['ha1', 'ha2', 'ha3', 'ha4', 'ha5', 'ha6'],
                   'walk_away': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5', 'fa6'],
                   'walk_toward': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6']},
        '_mirror': {'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3', 'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3'},
        '_ref': {'P1': [0, 1, 2], 'P2': [0, 1, 2], 'P3': [0, 3]},
        '_notes': ['walks ea / wa / ha: 6 frames, 3 from Flow + 3 by leg_swap on bare skin legs (profiles per sheet)',
                   'walk 3/4 back: H1 #2 has both legs the same tone; ha2 / ha5 = that frame with one leg darkened each way',
                   'walk back / front (fa4-6, ga4-6): mirrored',
                   'turnaround cells (ta*, tb*) carry a handbag; walks and poses do not'],
        '_seated': 'pc2',
        '_faces': {'tb3': 'right', 'pa1': 'front', 'pa3': 'back', 'pb1': 'front', 'pb3': 'back', 'pc1': 'front', 'pc2': 'front'},
    },
    # Ep 3 #3: the rock pigeon (belfry roost 1901, the 2018 court trusses). Not a person: no walk kit, no turn table, no
    # height normalisation to a human. '_creature': every sheet keeps ONE common scale (the median perched-side height
    # -> PIGEON_PX), so a flight frame's wingspan stays true to the perched bird; the scene sizes the card in metres
    # from the perched side cell (body ~0.32 m long, ~0.24 m tall standing). Cells: ps1-3 perched side R / front / back;
    # fs1-6 flight from the side (heading image-right, cycle order); fb1-6 flight from below (head up-frame); to1-3
    # take-off (crouch, wings up, launching; heading image-right).
    'pigeon': {
        'PE': ['ps1', 'ps2', 'ps3'],
        'FS': ['fs1', 'fs2', 'fs3', 'fs4', 'fs5', 'fs6'],
        'FB': ['fb1', 'fb2', 'fb3', 'fb4', 'fb5', 'fb6'],
        'TO': ['to1', 'to2', 'to3'],
        # Flow did NOT draw the four sheets at one bird size (the flight-from-below wingspan is narrower than the perched
        # bird is long), so the cells keep one pixel scale and set.json carries metres per pixel per group, read off
        # real sizes (widths in CUT cell px): perched side ps1 beak-to-tail 0.34 m; side flight fs body 0.36 m (wings folded into the width);
        # from below fb3 full wingspan 0.64 m; take-off to1 body 0.34 m. The scene sizes each card as w_px * m_per_px.
        '_creature': {'ref': ('PE', 0), 'px': 360, 'm_per_px': {'ps': 0.34 / 340, 'fs': 0.36 / 158, 'fb': 0.64 / 214, 'to': 0.34 / 272}},
        '_notes': ['creature set: no walks / turn table; flap cycles fs1-6 (side) and fb1-6 (below) as card flipbooks on twos',
                   'one scale for all four sheets (Flow drew them at one size); stand = ps1 (perched side)'],
        '_faces': {'ps2': 'front', 'ps3': 'back', **{f'fs{i}': 'right' for i in range(1, 7)}, **{f'fb{i}': 'up' for i in range(1, 7)}},
    },
    # ================= Ep 3 Kawit, June 12, 1898 (sheets Nov 30; KAWIT_SHOTS.md). No walk kits: they stand or pose.
    # Read off ep3/cards_scan/_<id>.png by eye (Nov 30); where the KAWIT_SHOTS.md table and the drawing differ, the drawing
    # wins (noted). '_cellscale' {cell: k}: Flow shrank the body to fit a raised flag / hat / handkerchief into the sheet's
    # height, so those cells are scaled up until the body matches the standing figure (measured head-top to sole).
    'bautista98': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb2'],                # front, 3/4 front R, profile R, back
        'A2': ['tb1', None, 'tb3'],                        # 3/4 back R, back (dup of A1 #4), 3/4 front LEFT (a true tb3)
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],                # reading the Act: front, 3/4 front R, profile R, 3/4 back LEFT
        'P2': ['pb1', 'pb2', 'pb3'],                       # the flag raise, a 3-step action: folded at chest, lifting (3/4), held high (front)
        'P3': ['pc1', 'pc2', 'pc3'],                       # flag held high: near-front (turned a touch R), 3/4 back R, back
        '_ref': {'P1': [0, 1, 2, 3], 'P2': [0, 1]},
        # head-top to sole measured against ta1 (Nov 30 ruler sheet): the flag-high bodies are drawn 8-12 % small
        '_cellscale': {'pb3': 1.08, 'pc1': 1.11, 'pc2': 1.12, 'pc3': 1.09},
        '_notes': ['no walks (he stands at the window); pb1 > pb2 > pb3 = the flag raise in 3 steps, then pc* held',
                   'pa4 reading 3/4 back LEFT; pc2/pc3 for the K4 reverse from inside the hall'],
        '_faces': {'pa4': 'left', 'pb1': 'front', 'pb3': 'front', 'pc1': 'front', 'pc3': 'back'},
    },
    'aguinaldo98': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb2'],                # front, 3/4 front R, profile R, back
        'A2': ['tb1', None, None, 'tb3'],                  # 3/4 back R, back, back (dups), 3/4 front LEFT
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],                # hands out on the sill (front), applauding front, applauding 3/4 front R, back looking out (head R)
        '_ref': {'P1': [0, 1, 2, 3]},
        '_notes': ['no walks; pa1 hands on the sill, pa2/pa3 applauding, pa4 from behind looking out (K4)'],
        '_faces': {'pa1': 'front', 'pa2': 'front'},
    },
    # the band of San Francisco de Malabon: one set per musician (so the person kit's costume picks the player). Cells:
    # ta1 / pa1 = front playing A / B (the 2-frame loop), ta2 = 3/4 front R (playing), tb1 = 3/4 back (Flow drew every
    # one turned LEFT), tb2 = back (band98_B5). No profile: the turn table's +-90 falls to the nearest (ta2 / tb1).
    'band98_cornet': {
        '_src': {'B1': 'band98_B1', 'B5': 'band98_B5'},
        'B1': ['ta1', 'pa1', 'ta2', 'tb1'], 'B5': ['tb2', None, None, None],
        '_stand_sheets': ['B1', 'B5'], '_ref': {'B1': [0, 1, 2, 3], 'B5': [0, 1, 2, 3]},
        '_notes': ['playing loop ta1 <> pa1 (front A / B) on twos; tb1 drawn 3/4 back LEFT; tb2 from band98_B5'],
        '_faces': {'pa1': 'front', 'tb1': 'left'},
    },
    'band98_tuba': {
        '_src': {'B2': 'band98_B2', 'B5': 'band98_B5'},
        'B2': ['ta1', 'pa1', 'ta2', 'tb1'], 'B5': [None, 'tb2', None, None],   # B2 #3/#4 touch at x ~1040
        '_splitx': {'B2': [1037]},                                       # (split_by_legs cut between one man's legs)
        '_stand_sheets': ['B2', 'B5'], '_ref': {'B2': [0, 1, 2, 3], 'B5': [0, 1, 2, 3]},
        '_notes': ['playing loop ta1 <> pa1 on twos; B2 #3/#4 split at the feet (their bells touch)'],
        '_faces': {'pa1': 'front', 'tb1': 'left'},
    },
    'band98_clarinet': {
        '_src': {'B3': 'band98_B3', 'B5': 'band98_B5'},
        'B3': ['ta1', 'pa1', 'ta2', 'tb1'], 'B5': [None, None, 'tb2', None],   # B3's template box lines: strip_lines
        '_stand_sheets': ['B3', 'B5'], '_ref': {'B3': [0, 1, 2, 3], 'B5': [0, 1, 2, 3]},
        '_notes': ['playing loop ta1 <> pa1 on twos'],
        '_faces': {'pa1': 'front', 'tb1': 'left'},
    },
    'band98_drum': {
        '_src': {'B4': 'band98_B4', 'B5': 'band98_B5'},
        'B4': ['ta1', 'pa1', 'ta2', 'tb1'], 'B5': [None, None, None, 'tb2'],
        '_stand_sheets': ['B4', 'B5'], '_ref': {'B4': [0, 1, 2, 3], 'B5': [0, 1, 2, 3]},
        '_notes': ['playing loop ta1 <> pa1 (sticks up L / up R) on twos'],
        '_faces': {'pa1': 'front', 'tb1': 'left'},
    },
    # townspeople in their best. The man: barong tagalog, straw hat. A1 = front, profile R, profile R (dup), back
    # (the table's '3/4 front' isn't drawn: ta2 / tb1 come from P2's looking-up figures, which suit a crowd at the window)
    'ph98_man': {
        '_src': {'C': 'ph98_C'},
        'A1': ['ta1', 'ta3', None, 'tb2'],
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],                # cheering, hat raised: front, 3/4 back R, 3/4 back LEFT (fist up, no hat), back
        'P2': ['pb1', 'ta2', 'tb1'],                       # applauding front; looking up 3/4 front R (= ta2); looking up 3/4 back R (= tb1)
        'C': ['pc1', 'pc2', None, None],                   # the concept: man front, man back (variants)
        '_ref': {'P2': [0, 1, 2], 'C': [0, 1]},
        '_cellscale': {},
        '_notes': ['no walks (the K1 lane walkers are the Ep 2 villagers); ta2 / tb1 = looking up (P2 #2/#3)',
                   'pa* hat raised cheering, pb1 applauding, pc1/pc2 concept variants'],
        '_faces': {'pa1': 'front', 'pa3': 'left', 'pa4': 'back', 'pb1': 'front', 'pc1': 'front', 'pc2': 'back'},
    },
    # facing v3 test set (Dec 1): the pose-guide mannequin, rendered by ep3/tools/v3test_set.py (exec of
    # pose_guides.py) at the 9 stand bearings, the 5 walk bearings (all 6 frames rendered: no leg_swap) and a seated
    # pose at 0/45/90/135/180. Right limbs dark, left light, so a mirror shows as the dark side swapping.
    'v3test': {
        '_srcdir': 'tests/lookdev/assets/sprites/c_v3test/_sheets', '_facing': 3,
        'T1': None, 'T2': None, 'T3': None,
        'G1': ['ga1', 'ga2', 'ga3'], 'G1b': ['ga4', 'ga5', 'ga6'],
        'W1': ['wa1', 'wa2', 'wa3'], 'W1b': ['wa4', 'wa5', 'wa6'],
        'E1': ['ea1', 'ea2', 'ea3'], 'E1b': ['ea4', 'ea5', 'ea6'],
        'H1': ['ha1', 'ha2', 'ha3'], 'H1b': ['ha4', 'ha5', 'ha6'],
        'F1': ['fa1', 'fa2', 'fa3'], 'F1b': ['fa4', 'fa5', 'fa6'],
        'P1': ['pa1', 'pa2', 'pa3'], 'P2': ['pa4', 'pa5'],
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pa4': 135, 'pa5': 180},
        '_seated': 'pa',
        '_notes': ['synthetic mannequin set for the facing v3 engine test (not a character)'],
    },
    # the woman: baro at saya with a panuelo. A1 = 3/4 front R, profile R, 3/4 back R (near back); front / back from ph98_C
    'ph98_woman': {
        '_src': {'C': 'ph98_C'},
        'A1': ['ta2', 'ta3', 'tb1'],
        'C': [None, None, 'ta1', 'tb2'],
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],                # waving a handkerchief: front, 3/4 back R, 3/4 back R (nearer back), back
        'P2': ['pb1', 'pb2', 'pb3', 'pb4'],                # applauding front; hand on heart looking up 3/4 front R; back looking up; hands clasped 3/4 back R
        '_ref': {'P2': [0, 1, 2, 3], 'C': [2, 3]},
        '_cellscale': {},
        '_notes': ['no walks; ta1 / tb2 from the concept sheet ph98_C', 'pa* waving a handkerchief, pb1 applauding, pb2 hand on heart'],
        '_faces': {'pa1': 'front', 'pa4': 'back', 'pb1': 'front', 'pb3': 'back'},
    },
}

# ================= Dec 1: the scene agents' sheets (ch 3 - ch 12; logs in the style repo ep3/scenes/ch*_LOG.md).
# Stand cells are named by the bearing the logs MEASURED (Flow rarely drew a true 22.5): s040 = drawn at ~40.
# New keys (cut_cards_ep3.py): '_height' standing px (one adult scale: men 680, women 640), '_height_m' (the
# person kit height to use: men 1.70, women 1.60), '_headscale' ('auto' / k) + '_headscale_src' {sheet: k} (v1 sheets
# merged in), '_headtarget' (6.8 for a set measured to a hat's crown), '_bodyh' {cell: raw px} / '_bodyscale' [cells]
# (standing poses holding something over the head: scaled by the body, head-top to sole), '_flip' [cells] (drawn the
# wrong way), '_recolour', '_drawn' {cell: deg}. 'v1...' codes are an older set's sheets ('_src').
SPEC.update({
    # ---- ch 3: the Filipino revolutionary soldier, 1898 (white rayadillo-cut cotton, straw hat with red band, rifle).
    # No T sheets yet: the rifle-at-rest P1b figures stand in (150, 180, 20).
    'phsol98': {
        'P1b': ['s150', 's180', 's020'],
        'E1': ['ea1', 'ea2', 'ea3'],                       # profile R: contact, down, passing (PG_profile_a)
        'H1': ['ha1', 'ha2', 'ha3'],                       # 3/4 back R (PG_q_back_a), far arm / leg grey-blue
        '_legswap': {'ea4': ('E1', 0, {}), 'ea5': ('E1', 1, {}), 'ea6': ('E1', 2, {'cross': True}),
                     'ha4': ('H1', 0, {}), 'ha5': ('H1', 1, {}), 'ha6': ('H1', 2, {'cross': True})},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'],
                   'walk_away34': ['ha1', 'ha2', 'ha3', 'ha4', 'ha5', 'ha6']},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['no T1-T3 yet: stands are the rifle-at-rest P1b figures (150, 180, 20)',
                   'walks ea / ha: 3 Flow + 3 leg_swap (profile phsol98: white trousers + bare shins, waist_min 0.5)'],
    },
    # ---- ch 3 Kawit v2 (the 7.4-head redo), merged with the v1 sets' cells where v2 lacks a view
    'bautista98v2': {
        '_src': {'v1A1': 'bautista98_A1', 'v1A2': 'bautista98_A2', 'v1P2': 'bautista98_P2'},
        'T1b': ['s000', 's040', 's055'],                   # PG_T1 on the final concept
        'T1': [None, None, 's090', None],                  # off-guide (old 4-view layout): only its profile is kept
        'T2': [None, None, 's150'],                        # off-guide: ~45 (dup), 90 (dup), back-ish ~150
        'v1A1': [None, None, None, 's180'],                # v1 back
        'v1A2': ['s135', None, None],                      # v1 3/4 back R
        'P2': ['pa1', 'pa2', 'pa3'],                       # reading the Act: 0, 45, 90
        'P1': ['pb1', 'pb2', 'pb3'],                       # flag held overhead: 0, 45, 90 (the flag is a Blender cloth card)
        'P1b': ['pb4', 'pb5', 'pb6'],                      # flag overhead: 3/4 back ~150, back, near-front ~15 (K4)
        'v1P2': ['pc1', 'pc2', None],                      # v1 flag raise steps: folded at the chest, lifting (3/4)
        '_ref': {'P2': [0, 1, 2], 'v1P2': [0, 1]},
        '_bodyh': {'pb1': 478, 'pb2': 476, 'pb3': 478},    # Flow shrank the body under the flag (read off the scan)
        '_bodyscale': ['pb4', 'pb5', 'pb6'],
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 45, 'pb3': 90, 'pb4': 150, 'pb5': 180, 'pb6': 15,
                      'pc1': 0, 'pc2': 40},
        '_faces': {'pb5': 'back'},
        '_height': 680, '_height_m': 1.70, '_headscale': 0.944, '_headscale_src': {'v1A1': 0.828, 'v1A2': 0.828, 'v1P2': 0.828},
        '_notes': ['v2 stands 0/40/55/90/150 + v1 135/180 (v1 head scale 0.828: v1 front measured 6.14)',
                   'no walks (he stands at the window)'],
    },
    'aguinaldo98v2': {
        '_src': {'v1A1': 'aguinaldo98_A1', 'v1P1': 'aguinaldo98_P1'},
        'v1A1': ['s000', None, None, None],                # v1 front (v2 has no T1)
        'T2': ['s040', 's090', 's120'],
        'T3': ['s150', None, 's180'],                      # the two left figures came out alike (~150): one kept
        'v1P1': ['pa1', 'pb1', 'pb2', 'pc1'],              # v1: hands on the sill (0); applauding 0 / 40; from behind looking out
        '_ref': {'v1P1': [0, 1, 2, 3]},
        '_bearings': {'pa1': 0, 'pb1': 0, 'pb2': 40, 'pc1': 180},
        '_faces': {'pc1': 'back'},
        '_height': 680, '_height_m': 1.70, '_front': 's000',
        '_headscale': 0.932, '_headscale_src': {'v1A1': 0.874, 'v1P1': 0.874},   # v2 6.78 (ch 3 log), v1 6.42 (measured)
        '_notes': ['v2 T2/T3 (40/90/120/150/180) + v1 front and poses (v1 head scale 0.874)', 'no walks'],
    },
    'ph98_manv2': {
        '_src': {'v1A1': 'ph98_man_A1', 'v1P1': 'ph98_man_P1', 'v1P2': 'ph98_man_P2'},
        'v1A1': [None, 's090', None, None],                # v1 front, profile R, (dup), back: only the profile kept (Dec 2)
        'v1P2': ['pb1', None, None],                       # v1 applauding front; looking up 3/4 front R / 3/4 back R (v2 T sheets now)
        # (Dec 2) round 3 v2 turnaround: T1 0 / ~20 / ~35, T3 ~145 / ~160 / 180 (opaque barong, boater)
        'T1_r3': ['s000', 's020', 's035'],
        'T3_r3': ['s145', 's160', 's180'],
        'v1P1': ['pc1', 'pc2', 'pc3', 'pc4'],              # v1 cheering, hat raised: 0, 140, 140 LEFT (fist up), 180
        'P1': ['pa1', 'pa2', 'pa3'],                       # v2 cheering, hat raised in the right hand: 0, 45, 90
        'E1': ['ea1', 'ea2', 'ea3'],                       # profile R: contact, down, passing
        'W1': ['wa1', 'wa2', None],                        # 3/4 front R (~45): frame 3 repeats a contact (dropped)
        '_ref': {'v1P2': [0, 1, 2], 'v1P1': [2]},
        '_bodyscale': ['pa1', 'pa2', 'pa3', 'pc1', 'pc2', 'pc4'],      # (pc3: fist beside the head, the head is the top)
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pc1': 0, 'pc2': 140, 'pc3': 140, 'pc4': 180},
        '_faces': {'pc3': 'left', 'pc4': 'back'},
        '_height': 680, '_height_m': 1.70, '_headtarget': 6.8,
        '_headscale': 0.9, '_headscale_src': {'v1A1': 0.8, 'v1P1': 0.8, 'v1P2': 0.8}, '_renorm': 'per_k',
        '_legswap': {'ea4': ('E1', 0, {}), 'ea5': ('E1', 1, {}), 'ea6': ('E1', 2, {'cross': True}),
                     'wa3': ('W1', 0, {}), 'wa4': ('W1', 1, {})},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4']},
        '_notes': ['stands from v2 T1 / T3 (Dec 2: 0/20/35/145/160/180) + the v1 profile (90); walks and the hat-raise from v2',
                   'head fix k 0.9 on every v2 sheet (T front 6.39 -> ~7 with the boater), 0.8 on v1; each k group renormalised on its own stands',
                   'walks: ea 3 Flow + 3 leg_swap; wa 2 Flow (contact, down) + 2 leg_swap'],
    },
    'ph98_womanv2': {
        '_src': {'v1A1': 'ph98_woman_A1', 'v1P1': 'ph98_woman_P1', 'v1P2': 'ph98_woman_P2'},
        # (Dec 2) the v1 concept's front / back (v1C) dropped: v2 round 3 T1b / T3 replace them
        'v1A1': [None, 's090', None],                      # v1 3/4 front R ~30, profile R, near back ~160: only the profile kept
        # T1b (the redo: opaque sleeves; T1_r3 rejected, see-through sleeves) 0 / ~25 / ~35; T3 ~150 / ~160 / 180
        'T1b_r3': ['s000', 's025', 's035'],
        'T3_r3': ['s150', 's160', 's180'],
        # T3 #1's sleeves let the arm show through (pinkish cream): the arm tone recoloured to the sleeve cream
        '_recolour': {'s150': [((229, 205, 181), (240, 228, 200), 24)]},
        'P1': ['pa1', 'pa2', 'pa3'],                       # v2 waving a handkerchief: 0, 45, 90 (figs 1-2 the LEFT hand)
        'v1P1': [None, 'pa4', None, 'pa5'],                # v1 waving from behind: 3/4 back R ~150, back
        'v1P2': ['pb1', 'pb2', 'pb3', 'pb4'],              # v1 applauding 0; hand on heart ~30; back looking up; hands clasped ~150
        'E1': ['ea1', 'ea2', 'ea3'],                       # profile R: contact, down, passing (skirt)
        'W1': ['wa1', 'wa2', None],                        # 3/4 front R: frame 3 drifted to profile (dropped)
        '_ref': {'v1P2': [0, 1, 2, 3], 'P1': [0, 1, 2]},
        '_bodyscale': ['pa4', 'pa5'],                      # (v2 P1: the hand is below the head top)

        '_flip': ['pa1'],                                  # the front wave mirrored onto her right hand
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pa4': 150, 'pa5': 180, 'pb1': 0, 'pb2': 30, 'pb3': 180, 'pb4': 150},
        '_faces': {'pa5': 'back', 'pb3': 'back'},
        '_height': 640, '_height_m': 1.60,
        '_headscale': 0.84, '_headscale_src': {'v1A1': 0.8, 'v1P1': 0.8, 'v1P2': 0.8},   # v2 6.2, v1 5.94
        '_renorm': 'per_k',                                # (Dec 2) each k group renormalised on its own stands
        '_notes': ['stands from v2 T1b / T3 (Dec 2: 0/25/35/150/160/180) + the v1 profile (90); walks and the wave from v2',
                   'head fix k 0.84 on every v2 sheet (T1b ~6.1-6.4 heads to the chin -> ~7.3), 0.8 on v1; s150 sleeve arm tone filled',
                   'walks ea (3) / wa (2): Flow frames only, the legs are under the skirt (no leg_swap)'],
    },
    # ---- ch 4-5: the Olympia's stoker (singlet, navy dungarees, red sweat rag, cap, boots) and the coaling porter
    'stoker98': {
        'T1': ['s000', 's035', None],                      # 0, ~35, ~45 (close to ~35: dropped; T2 #1 is ~45 too)
        'T2': [None, 's090', None],                        # ~45 (dup), 90, a back view where 112.5 was asked (T3 has a better 180)
        'T3': ['s135', 's155', 's180'],
        'G1': ['ga1', 'ga2', 'ga3'], 'W1': ['wa1', 'wa2', 'wa3'], 'E1': ['ea1', 'ea2', 'ea3'],
        'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P1b': ['pa1', 'pa2', 'pa3'],                      # shovel cycle near profile (~80): scoop in the coal, loaded at the hip, throw
        'P2': ['pb1', 'pb2', 'pb3'],                       # shovel cycle from behind ~135 (frame 1 drawn facing LEFT: flipped)
        '_flip': ['pb1'],
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_bearings': {'pa1': 80, 'pa2': 80, 'pa3': 80, 'pb1': 135, 'pb2': 135, 'pb3': 135},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['walks wa / ea / ha: 3 Flow frames only; the far leg is barely darker, leg_swap finds only the far boot (Flow top-up: far leg in shadow tone)',
                   'shovel cycles: pa1-3 near profile (P1b, both hands on the handle), pb1-3 from behind 135',
                   'walk front / back (ga4-6, fa4-6): mirrored'],
    },
    'porter98_m': {
        'E1b': ['ea1', 'ea2', 'ea3', 'ea4'],               # profile R, basket on the near (left) shoulder: contact, passing, passing, contact
        'W1': ['wa1', 'wa2', 'wa3'],                       # 3/4 front ~40, basket on the left shoulder
        'P1': ['pa1', 'pa2', 'pa3'],                       # passing a basket up overhead: 0, ~30, 90 (the CS2 basket chain)
        # (Dec 2, round 3) empty-handed turnaround: T1 0 / ~25 / ~35, T3 ~145 / ~165 / 180
        'T1_r3': ['s000', 's025', 's035'],
        'T3_r3': ['s145', 's165', 's180'],
        # basket-chain cycles, cells in cycle order (take from below, lift at the chest, hand up overhead) = the sheet's
        # f3, f2, f1: P2 at ~45-70 (f1 ~55, f2 ~45, f3 ~70; filed 50), P3 near profile (f1 / f2 ~80, f3 ~70; filed 80)
        'P2_r3': ['pb3', 'pb2', 'pb1'],
        'P3_r3': ['pc3', 'pc2', 'pc1'],
        # (Dec 3, round 8) empty hands round a basket rim, ~80 facing R: RECEIVE (lean, hands at hip / knee), CARRY (chest),
        # PASS UP (overhead), for the 3D basket handoffs in ch45 CS2. Cut by ep3/tools/porter_hands_r8.py (this sheet only,
        # + a fingertip fringe fix); '_bodyh' 618 = x1.1003, matched to the pc cells. Hand / rim / foot px in set.json.
        'H1_r8': ['ph1', 'ph2', 'ph3'],
        # he always carries the basket: every cell is scaled by the BODY (head-top to sole, read off the sheets);
        # P2 / P3: f1 stands upright (head cloth top to sole 617 / 610 px, head tilted back: ~630 / ~622 upright), the
        # bent f2 / f3 take the same sheet scale
        '_bodyh': {'ea1': 606, 'ea2': 606, 'ea3': 606, 'ea4': 606, 'wa1': 607, 'wa2': 607, 'wa3': 607,
                   'pa1': 560, 'pa2': 542, 'pa3': 550,
                   'pb1': 630, 'pb2': 630, 'pb3': 630, 'pc1': 622, 'pc2': 622, 'pc3': 622, 'ph1': 618, 'ph2': 618, 'ph3': 618},
        '_bearings': {'pa1': 0, 'pa2': 30, 'pa3': 90, 'pb1': 50, 'pb2': 50, 'pb3': 50, 'pc1': 80, 'pc2': 80, 'pc3': 80,
                      'ph1': 80, 'ph2': 80, 'ph3': 80},
        '_src': {'H1_r8': 'porter_H1_r8'}, '_despill': ('ph',),
        '_legswap': {'wa4': ('W1', 0, {}), 'wa5': ('W1', 1, {}), 'wa6': ('W1', 2, {'cross': True})},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6']},
        '_facing': 3,
        # head: the concept measured ~6.75 to the neck with the head cloth (ch45 log); the basket cells can't be
        # measured, so they keep k 1. The T sheets came out ~6.5 heads (cloth included): k 0.9 (-> ~7, as P2 / P3),
        # renormalised on their own (per_k) so the basket cells keep their size
        '_headscale_src': {'T1_r3': 0.9, 'T3_r3': 0.9}, '_renorm': 'per_k',
        '_height': 680, '_height_m': 1.70,
        '_notes': ['stands from the round 3 T1 / T3 (0/25/35/145/165/180, empty hands; head fix k 0.9)',
                   'basket chain: pa P1 overhead pass (0/30/90); pb (~50) and pc (~80) cycles take-from-below > lift > hand up (P2 / P3)',
                   'E1 superseded by E1b (all four frames carry the basket)'],
    },
    # (Dec 2, round 2) the woman porter of the basket chain: head cloth, grey jacket, dark batik sarong, sandals
    'porter98_w': {
        'T1_r2': ['s000', 's015', 's035'],
        'T3_r2': ['s140', 's160', 's180'],
        'W1_r2': ['wa1', 'wa2', 'wa3'],                    # drawn ~60 (asked 45), filed at the 45 walk slot; faces blank
        'E1_r2': ['ea1', 'ea2', 'ea3'],                    # profile R, far leg + arm dark; all three near leg forward
        'P1_r2': ['pa1', 'pa2', 'pa3'],                    # basket of coal held overhead: 0, ~30, 90; faces blank
        # P1: the basket sits on the head cloth; body (cloth top to sole) 509 / 510 / 504 px against 663 on T1
        '_bodyh': {'pa1': 509, 'pa2': 510, 'pa3': 504},
        '_bearings': {'pa1': 0, 'pa2': 30, 'pa3': 90},
        '_faces': {'pa1': 'front'},
        # ~6.0-6.6 heads to the chin with the cloth (round 2 log; 6.65 by the cutter's measure): k 0.88 on every sheet
        '_headscale': 0.88,
        '_height': 640, '_height_m': 1.60,
        '_notes': ['round 2 sheets: T1 (0/15/35), T3 (140/160/180), W1 (~60), E1, P1 basket overhead (0/30/90)',
                   'W1 and P1 faces drawn blank (Flow): fine at distance, a Flow redo if she is seen close',
                   'head fix k 0.88 (head cloth included)'],
    },
    # (Dec 2, round 3) the plain sailor tipping coal baskets: jumper, collar, neckerchief, flat cap, bell-bottoms
    'seaman98': {
        'P1_r3': ['pa1', 'pa2', 'pa3'],                    # profile R ~80: full basket at the chest, tipped at the shoulder, emptied
        # (Dec 2, round 6) P1q45 the same tipping cycle at ~30 (three-quarter front, facing image-right): full basket at
        # the waist, raised to the shoulder and tipping, upside down with the coal falling (kept). Plain working dress.
        # f1 / f2 upright ('_ref'). Cap and head at 680 px match pa1 / pa2: no head fix
        'P1q45_r6': ['pb1', 'pb2', 'pb3'],
        '_ref': {'P1_r3': [0, 1], 'P1q45_r6': [0, 1]},     # (f1 / f2 stand upright; f3 leans into the tip)
        '_bearings': {'pa1': 80, 'pa2': 80, 'pa3': 80, 'pb1': 30, 'pb2': 30, 'pb3': 30},
        '_stand': 'pa1', '_facing': 3,
        '_height': 680, '_height_m': 1.70,
        '_notes': ['only the tipping cycle (P1, ~80): pa1 full basket at the chest, pa2 tipping at the shoulder, pa3 emptied (the falling coal kept)',
                   'round 6: pb tipping cycle at ~30 (P1q45: full / tipping at the shoulder / emptied, the falling coal kept)',
                   'no stands or walks: set.json stand_h is the body height; Flow top-ups: T1-T3, tipping at 135'],
    },
    # ---- ch 6-7: Pvt. William Grayson, 1st Nebraska, Feb 4 1899 (navy flannel shirt, campaign hat, sky-blue trousers,
    # leggings, trapdoor rifle), and the Filipino soldier at Santa Mesa (pale rayadillo, straw hat, bare feet)
    'grayson99': {
        'T1': ['s000', 's025', None, 's055'],              # 4 figures: 0, ~25, ~35 (between: dropped), ~55. Rifle slung left
        'T2': [None, None, 's090', None],                  # copied the concept (0, 40, 90, 180): only the 90 kept
        'T2b': [None, None, None],                         # failed retry (boots, ~35, 90, 180): nothing new
        'T3': ['s135', 's155', 's180'],                    # rifle on the RIGHT shoulder in these
        'G1': ['ga1', 'ga2', 'ga3'], 'E1': ['ea1', 'ea2', 'ea3'], 'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        # (Dec 2) round 2 W1 at ~38: contact, down, passing; rifle slung on his RIGHT shoulder (left in T1/G1/E1)
        'W1_r2': ['wa1', 'wa2', 'wa3'],
        # the first W1 was drawn at ~70 (nearly profile, f3 repeats f1): its nearest walk slot is 90, which E1 fills better: dropped
        'P1': ['pa1', 'pa2', 'pa3'],                       # rifle at rest / on guard: 0, ~40, 90
        'P2': ['pa4', 'pa5', 'pa6'],                       # rifle at rest: ~150, 180, ~35
        'P3': ['pb1', None, 'pb3'],                        # calling out (halt palm): 0, (f2 holds TWO rifles: dropped), 90
        'P4': ['pc1', 'pc2', 'pc3'],                       # aiming: ~30, ~50, ~70
        # (Dec 2, round 4) P4b aiming seen from behind: ~120 (aims image-right), ~150, ~200 (aims image-LEFT and away:
        # filed as 160 drawn 'left', the hook's mirror gives 160 to the right); P5b (the redo; P5_r4 rejected) the raise
        # at ~65: port across the chest > halfway > aimed, a pe cycle group. Both scaled by '_bodyh' (= the sheet's
        # median standing height, so the set's default pose scale is untouched); heads match s055 / s135 / s155 by hat
        # brim (99 vs 103, 97-108 vs 99-100 px at 680): no head fix
        'P4b_r4': ['pd1', 'pd2', 'pd3'],
        'P5b_r4': ['pe1', 'pe2', 'pe3'],
        '_ref': {'P1': [0, 1, 2], 'P2': [0, 1, 2], 'P3': [0, 2]},
        '_bearings': {'pa1': 0, 'pa2': 40, 'pa3': 90, 'pa4': 150, 'pa5': 180, 'pa6': 35, 'pb1': 0, 'pb3': 90,
                      'pc1': 30, 'pc2': 50, 'pc3': 70, 'pd1': 120, 'pd2': 150, 'pd3': 160, 'pe1': 65, 'pe2': 65, 'pe3': 65},
        '_bodyh': {'pd1': 541, 'pd2': 541, 'pd3': 541, 'pe1': 660, 'pe2': 660, 'pe3': 660},
        '_faces': {'pa5': 'back', 'pd3': 'left'},
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_legswap': {'ha4': ('H1', 0, {'profile': 'grayson99_h'}), 'ha5': ('H1', 1, {'profile': 'grayson99_h'}),
                     'ha6': ('H1', 2, {'profile': 'grayson99_h', 'cross': True})},
        '_walks': {'walk_away34': ['ha1', 'ha2', 'ha3', 'ha4', 'ha5', 'ha6']},
        '_notes': ['3/4 front walk from the round 2 W1 (~38; the first W1, drawn ~70, dropped); rifle on the right shoulder there',
                   'ea: 3 Flow frames (leg_swap misses the far legging in profile); ha: 3 Flow + 3 leg_swap', 'F1 f1 is nearly a standing pose (weak)',
                   'rifle on the left shoulder in T1/G1/E1, on the right in T3/H1 (Flow)',
                   'round 4: pd aiming from behind 120 / 150 / 160 (pd3 drawn aiming image-left: mirrored by the hook); pe the raise at ~65 (port > halfway > aimed), step pe1-pe3'],
    },
    'ph99_sol': {
        'T1': ['s000', 's035', None],                      # 0, ~35, ~40 (dup)
        'T3': ['s180', None, 's090', 's170', None],        # 5 figures: 180, faceless ~30 (reject), 90 rifle at the trail, ~170, 180 no rifle (dup)
        '_splitx': {'T3': [862]},                          # the profile's rifle touches the ~170 figure: cut at its muzzle
        'G1b': ['ga1', 'ga2', 'ga3'],                      # G1 rejected (far limbs solid black-navy)
        'E1': ['ea1', 'ea2', 'ea3', 'ea4'],                # 4 figures, profile walk (far leg NOT darker: no leg_swap)
        # W1: only f1 is clean (f2 ~90 without the rifle, f3 near leg grey): dropped
        # (Dec 2) round 2: W1 ~40, H1 ~140 (contact, down, passing), F1 back 180 (short strides): fa4-6 mirrored
        'W1_r2': ['wa1', 'wa2', 'wa3'],
        'H1_r2': ['ha1', 'ha2', 'ha3'],
        'F1_r2': ['fa1', 'fa2', 'fa3'],
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['3/4 front, 3/4 back and back walks from the round 2 W1 (~40), H1 (~140), F1 (180; fa4-6 mirrored)',
                   'ea: the 4 Flow frames as drawn (the far leg is not darker, so no leg_swap)'],
    },
    # ---- ch 8: the 1899 US volunteer (navy shirt, campaign hat, sky-blue trousers, leggings, blanket roll, rifle slung
    # on the right shoulder) and a Filipino villager fleeing with a carrying pole (salakot, camisa, rolled trousers)
    'us_vol99': {
        'T1': ['s000', 's030', 's045'],
        'T1alt': [None, None, None],                       # 0, ~30, a profile with no rifle: T2's profile is better
        'T2': [None, 's090', 's150'],                      # ~50 (next to T1's 45: dropped), 90, ~150
        'T3': ['s135', 's180', None],                      # ~135, 180, 180 (dup)
        'G1': ['ga1', 'ga2', 'ga3'],                       # drawn ~12 % small (normalised); frame 2 the down pose (lower by nature)
        'W1': ['wa1', 'wa2', 'wa3'],                       # ~40 (asked for H1, Flow drew a 3/4 FRONT walk); ~15 % small
        'E1': ['ea1', 'ea2', 'ea3'], 'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        '_ref': {'G1': [0, 2]},                            # (the down frame keeps the sheet's scale, not its own)
        # (Dec 2, round 4) seated on a grey block (a SEAT he sits on, drawn on request as the wall stand-in: kept),
        # rifle across the knees: ~55, ~140, 180. One sheet scale from the hat brim against s135 (111 -> 99.7 px):
        # x0.90 (the hook sizes a seated card by the head height anyway)
        'SIT_r4': ['pa1', 'pa2', 'pa3'],
        '_bodyh': {'pa1': 756, 'pa2': 756, 'pa3': 756},
        '_bearings': {'pa1': 55, 'pa2': 140, 'pa3': 180},
        '_faces': {'pa3': 'back'},
        '_seated': 'pa',
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_legswap': {'ha4': ('H1', 0, {}), 'ha5': ('H1', 1, {}), 'ha6': ('H1', 2, {'cross': True})},
        '_walks': {'walk_away34': ['ha1', 'ha2', 'ha3', 'ha4', 'ha5', 'ha6']},
        '_notes': ['W1 drawn at ~40, filed at the 45 walk slot', 'walk front / back (ga4-6, fa4-6): mirrored',
                   'ea / wa: 3 Flow frames (leg_swap does not find the far legging leg in profile / 3/4 front); ha: 3 Flow + 3 leg_swap',
                   'round 4: pa seated (55 / 140 / 180), rifle across the knees, ON A DRAWN GREY BLOCK (kept: it is his seat; set it on a wall or hide it behind one); poses.seated = pa'],
    },
    'ph_flee_man': {
        'F1': ['fa1', 'fa2', 'fa3'],                       # walk away (180) with the carrying pole and two bundles
        '_mirror': {'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_stand': 'fa2', '_facing': 3,
        '_height': 680, '_height_m': 1.70,
        '_notes': ['only a walk-away sheet: no stands, no other walks (Flow top-ups: T1-T3, E1 at least)',
                   'walk back (fa4-6): mirrored; set.json stand_h is the body height'],
    },
    # (Dec 2, round 4) a mother with a bundle on her head leading her boy (~6, at her left) away: one figure group per
    # cell. Body = her hair top (under the bundle, ~row 90 of 646) to the sole: 556 raw -> 640 px / 1.60 m. NOT mirrored
    # (a mirror would put the boy on her right every other step): fa1 fa2 fa3 fa2 ping-pong. No head fix (~6.4 heads to
    # the hair under the bundle; the fix would cut through the hand on the bundle)
    'ph_flee_pair': {
        'F1_r4': ['fa1', 'fa2', 'fa3'],
        '_bodyh': {'fa1': 556, 'fa2': 556, 'fa3': 556},
        '_walks': {'walk_away': ['fa1', 'fa2', 'fa3', 'fa2']},
        '_stand': 'fa2', '_facing': 3, '_faces': {'fa1': 'back', 'fa2': 'back', 'fa3': 'back'},
        '_height': 640, '_height_m': 1.60,
        '_notes': ['only a walk-away (180): woman + boy in one cell, the boy at her left; no stands, no other walks',
                   'walk back: 3 Flow frames played fa1 fa2 fa3 fa2 (no mirror: the boy would swap sides); legs change only a little',
                   'set.json stand_h is her body height (hair to sole); the bundle stands above it in the cell'],
    },
    # ---- ch 9: Peking relief, Aug 1900. The US Marine (campaign hat, navy shirt, braces, sky-blue trousers, leggings,
    # rifle) with full kit; the relief column (concept_relief_four: one scale, measured 7.1-7.7 heads with headgear on
    # the front views, so no head fix): a Sikh, a British, a Japanese and a Russian soldier, T2 each (Sikh also marching)
    'marine00': {
        'T1': ['s000', 's022', 's040'],
        'T0x': [None, None, None, None],                   # spare (concept layout copied): 0, ~35, 90, ~150
        'T2': [None, 's090', None],                        # ~30 (near T1's 22), 90, ~150 (T3 has it)
        'T2b': [None, None, 's135'],                       # ~50 (near 40), 90 (dup), ~135 (head turned to profile)
        'T3': ['s150', None, 's180'],                      # ~150, ~160 (near 150), 180
        'G1': ['ga1', 'ga2', 'ga3'], 'W1': ['wa1', 'wa2', 'wa3'], 'E1': ['ea1', 'ea2', 'ea3'],
        'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P1': ['pa1', 'pa2', 'pa3'],                       # kneeling, rifle upright: 0, 45, 90
        'P2': ['pa4', 'pa5', 'pa6'],                       # kneeling: ~135 (drawn facing LEFT: flipped), 180, ~22
        'P3': ['pb1', None, 'pb3'],                        # pointing: ~135 (rifle free-standing beside him), 180 (two rifles: bad), ~22
        'P3b': [None, 'pb2', None],                        # pointing 180 fixed (its left figure has two rifles)
        # (Dec 2, round 4) P4 hat held high, rifle upright in the left hand: ~160, 180, ~10 (pc); scaled by the body,
        # neck to sole matched to s000 / s150 / s180 (one sheet scale x1.108; '_bodyh' 614). P6 kneeling, rifle levelled:
        # Flow drew f1 ~225 and f3 ~250 aiming image-LEFT: flipped to 135 / 110 so all three face one way (pd1 135,
        # pd2 180, pd3 110); one sheet scale, the 180 figure's head at 0.74 of standing ('_bodyh' 609 / 0.74 = 823)
        'P4_r4': ['pc1', 'pc2', 'pc3'],
        'P6_r4': ['pd1', 'pd2', 'pd3'],
        # (Dec 2, round 6, ch 9) P7: seated on the ground, legs out, rifle across the thighs 0 / ~40 (pe1-2); standing,
        # rifle slung, field glass at the eyes ~120 / 180 (pf1-2). One sheet scale from the standing pair (678 raw,
        # '_bodyh', so the set's default pose scale is untouched). Hats at 680 px match s000 / s040 (seated) and s135 /
        # s180 (standing): no head fix. f1's muzzle and f2's butt nearly touch: the figure finder split them cleanly
        'P7_r6': ['pe1', 'pe2', 'pf1', 'pf2'],
        '_bodyh': {'pc1': 614, 'pc2': 614, 'pc3': 614, 'pd1': 823, 'pd2': 823, 'pd3': 823,
                   'pe1': 678, 'pe2': 678, 'pf1': 678, 'pf2': 678},
        '_flip': ['pa4', 'pd1', 'pd3'],
        '_ref': {'P3': [0, 2], 'P3b': [1]},
        # Flow drew the kneeling figures as tall as the standing ones (hat top = cell top, ~650 px): a man kneeling on
        # one knee has his head at ~0.74 of his standing height
        '_cellscale': {f'pa{i}': 0.74 for i in range(1, 7)},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pa4': 135, 'pa5': 180, 'pa6': 22, 'pb1': 135, 'pb2': 180, 'pb3': 22,
                      'pc1': 160, 'pc2': 180, 'pc3': 10, 'pd1': 135, 'pd2': 180, 'pd3': 110,
                      'pe1': 0, 'pe2': 40, 'pf1': 120, 'pf2': 180},
        '_faces': {'pa5': 'back', 'pb2': 'back', 'pc2': 'back', 'pd2': 'back', 'pe1': 'front', 'pf2': 'back'},
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['pa kneeling (P1 + P2), pb pointing (P3 / P3b)',
                   'round 4: pc hat held high (160 / 180 / 10); pd kneeling and aiming (135 / 180 / 110; 135 and 110 are Flow\'s image-left figures mirrored, so the rifle is in the other hand there)',
                   'walk front / back (ga4-6, fa4-6): mirrored',
                   'round 6: pe seated on the ground, rifle across the thighs (0 / 40); pf standing with the field glass, rifle slung (120 / 180; no strap drawn on pf2)',
                   'wa / ea / ha: 3 Flow frames; leg_swap tried (profiles marine00, marine00_h) and rejected: it splits the rifle and the leggings badly'],
    },
    'sikh00': {
        'T2': ['s035', 's080', 's150'],                    # rifle on the shoulder
        'E1': ['ea1', 'ea2', 'ea3'],                       # marching profile, rifle at the slope on the near shoulder
        # (Dec 2, round 6) T3: ~150, ~150 (dup), 180, at ease with the rifle at the order; only the 180 is new (T2's s150
        # is kept). F1 walking away 180, rifle slung on the right shoulder: fa1-3 + mirrors (the rifle changes shoulder on
        # the mirrored half). Turbans at 680 px match s035 / s150: no head fix
        'T3_r6': [None, None, 's180'],
        'F1_r6': ['fa1', 'fa2', 'fa3'],
        '_mirror': {'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3'},
        '_height': 680, '_height_m': 1.70,
        '_notes': ['stands 35 / 80 / 150 (T2, rifle on the shoulder) + 180 (round 6 T3, rifle at the order); no 0 / 22.5 / 135 stands',
                   'round 6: fa walk away 180 (F1, rifle slung on the right shoulder; fa4-6 mirrored, the rifle changes shoulder there); far limbs not drawn darker, no bandolier from the back'],
    },
    # (Dec 2, round 4) E1 marching profile, rifle at the slope above the helmet: scaled by the body (helmet top, row
    # ~19, to the sole: 556-560 raw, one value). Helmet width at 680: 98 vs s090 102: on scale, no head fix
    'brit00': {'T2': ['s035', 's090', 's145'], '_height': 680, '_height_m': 1.70,
               'E1_r4': ['ea1', 'ea2', 'ea3'],
               '_bodyh': {'ea1': 558, 'ea2': 558, 'ea3': 558},
               '_notes': ['T2 stands (35 / 90 / 145); round 4 E1 marching profile (rifle at the slope)']},
    # (Dec 2, round 6) E1 marching profiles, rifle at the slope (ea1-3; ea4-6 by leg_guide). Caps at 680 px match the T2
    # cells (jap00 s030 / s090, rus00 s035 / s090): no head fix (Flow's ~6.0 heads is hat-top to chin, as marine00's)
    'jap00': {'T2': ['s030', 's090', 's150'], '_height': 680, '_height_m': 1.70,
              'E1_r6': ['ea1', 'ea2', 'ea3'],
              '_notes': ['only T2 (30 / 90 / 150); dark outlines (style drift), fine at distance; cap star not painted out',
                         'round 6: ea marching profile (white summer uniform, no outlines, no cap star)']},
    'rus00': {'T2': ['s035', 's090', 's145'], '_height': 680, '_height_m': 1.70,
              'E1_r6': ['ea1', 'ea2', 'ea3'],
              '_notes': ['only T2 (35 / 90 / 145)', 'round 6: ea marching profile (rifle at the slope, greatcoat roll)']},
    # ---- ch 10-11: Balangiga 1901. bal_man (the townsman: sweeping, seated on the ground, running; no stands drawn),
    # ba_man / ba_woman / ba_child (Basey refugees at the zone line; the woman carries a sick child or a bundle on her head)
    'bal_man': {
        'P2': ['pa1', 'pa2', 'pa3'],                       # sweeping with a midrib broom: 0, 45, 90 (bent)
        'P1a': ['pb1', 'pb2', 'pb3'],                      # seated on the ground, knees up: 0 head down, ~20 head up, ~45 chin on arms
        'P1b': ['pb4', 'pb5', 'pb6'],                      # the same from behind: 135, ~160, 180
        'R1': ['pc1', 'pc2', 'pc3'],                       # running at ~75 (empty hands): a run cycle, kept as a pose group
        # (Dec 2, round 5) sweep cycles, both hands on the broom: SW45b (the redo) reach > mid-stroke > follow-through at
        # ~22 (pd1-3); SW90 f1 reach ~85 (pe1), f2 mid-stroke ~60 (pe2, chest open to the lens); f3 dropped (both hands
        # hidden behind him); f2 / f3 broom heads touch (the figure finder split them at the gap: checked)
        'SW45b_r5': ['pd1', 'pd2', 'pd3'],
        'SW90_r5': ['pe1', 'pe2', None],
        # (Dec 2, round 6; log TOPUPS_R6_LOG.md) the set's first STANDS, filed at the bearings Flow drew: T1 0 / ~20 (f3
        # ~30 dropped: between 20 and T2's 40), T2 ~40 / 90 / ~145, T3 ~160 / 180 (f1 ~150 dropped: T2's 145 is nearer the
        # 135 slot). SW135 the sweep from behind at ~155 / ~155 / ~150 (pf, reach > mid-stroke > broom between the feet;
        # f1's broom head ends ~5 px from f2's heel: split cleanly by the figure finder). CARRY standing with the twig-
        # piled bilao 30 / 90 / 150 (pg; darker green key (14, 208, 36): keyed fine). CW90 the carry walk at 90 (ph1-3
        # contact / down / passing, ph4-6 by leg_guide). RUN0 the run toward the lens at ~0 (pi1-3, a cycle group). SIT90b
        # seated on the ground at 90 / ~85 / 90 (pj: knees up, arms round the shins, leaning back on the hands; the first
        # SIT90 take is rejected). Scales: the stands by their own sheets (680); the rest one scale per sheet matched to
        # the stands by head width (CARRY 702 = its height, CW90 625, RUN0 780 (the run is 0.89 of standing), SIT90b 680
        # (seated 0.52)); SW135 its median / 0.93 like the other sweeps
        'T1_r6': ['s000', 's020', None],
        'T2_r6': ['s040', 's090', 's145'],
        'T3_r6': [None, 's160', 's180'],
        'SW135_r6': ['pf1', 'pf2', 'pf3'],
        'CARRY_r6': ['pg1', 'pg2', 'pg3'],
        'CW90_r6': ['ph1', 'ph2', 'ph3'],
        'RUN0_r6': ['pi1', 'pi2', 'pi3'],
        'SIT90b_r6': ['pj1', 'pj2', 'pj3'],
        '_headrot': {'pj2': 35},                           # (head bowed onto the knees: head fix done turned upright)
        '_despill': ['pd', 'pe', 'pf', 'pg', 'ph', 'pi', 'pj'],                # (r5 / r6 cells: the key's green between the fingers)
        # every sheet drawn at its own scale (seated figures as tall as a standing one): scaled by the body an upright
        # man would have: sweeping (bent) = 0.93 of upright, running 0.93, seated on the ground knees up 0.54
        '_bodyh': {**{f'pa{i}': 613 for i in (1, 2, 3)}, **{f'pc{i}': 630 for i in (1, 2, 3)},
                   **{f'pb{i}': 1055 for i in (1, 2, 3)}, **{f'pb{i}': 1030 for i in (4, 5, 6)},
                   **{f'pd{i}': 688 for i in (1, 2, 3)}, **{f'pe{i}': 688 for i in (1, 2)},   # (r5: one scale per sheet, its median / 0.93)
                   **{f'pf{i}': 700 for i in (1, 2, 3)}, **{f'pg{i}': 702 for i in (1, 2, 3)}, **{f'ph{i}': 625 for i in (1, 2, 3)},
                   **{f'pi{i}': 780 for i in (1, 2, 3)}, **{f'pj{i}': 680 for i in (1, 2, 3)}},   # (r6)
        '_bearings': {'pd1': 22, 'pd2': 22, 'pd3': 22, 'pe1': 85, 'pe2': 60, 'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 20, 'pb3': 45, 'pb4': 135, 'pb5': 160, 'pb6': 180,
                      'pc1': 75, 'pc2': 75, 'pc3': 75,
                      'pf1': 155, 'pf2': 155, 'pf3': 150, 'pg1': 30, 'pg2': 90, 'pg3': 150, **{f'ph{i}': 90 for i in range(1, 7)},
                      'pi1': 0, 'pi2': 0, 'pi3': 0, 'pj1': 90, 'pj2': 85, 'pj3': 90},
        '_faces': {'pb6': 'back', 'pi1': 'front', 'pi2': 'front', 'pi3': 'front'},
        # (r6) the stand is s000 now (it was pa1 with stand_h 680 while the set had no stands)
        '_seated': 'pb', '_facing': 3,
        # (r5) renormalised on the pre-round-5 cells only, so pa / pb / pc keep their size (renorm 1.01914)
        '_renorm_cells': [f'pa{i}' for i in (1, 2, 3)] + [f'pb{i}' for i in range(1, 7)] + [f'pc{i}' for i in (1, 2, 3)],
        '_height': 680, '_height_m': 1.70,
        '_headscale': 0.87,                                # the concept measured ~6.4 to the neck (ch 10-11 log): k = 5.4 / 6.2
        '_notes': ['pa sweeping, pb seated (front pb1-3, behind pb4-6), pc run cycle at ~75 (pa-pe scaled by an assumed body height; the round 6 stands match them by head width)',
                   'round 5: pd sweep cycle at ~22 (reach / mid-stroke / follow-through); pe sweep at 90: pe1 reach ~85, pe2 mid-stroke ~60 (follow-through dropped: hands hidden)',
                   'round 6: stands s000 s020 s040 s090 s145 s160 s180 (T1-T3, empty hands); pf sweep from behind ~155 / 155 / 150; pg standing with the twig bilao 30 / 90 / 150; ph carry walk 90 (6 frames, 4-6 by leg_guide); pi run toward the lens ~0 (3-frame cycle); pj seated on the ground 90 / 85 / 90',
                   'Flow top-ups: a plain walk kit (only the carry walk), the run at 22.5, a true 135 sweep, a clean 90 mid-stroke and follow-through'],
    },
    'ba_man': {
        'T1': ['s000', 's035', 's060', 's090'],            # 4 figures (concept layout copied): 0, ~35, ~60, 90
        'T2': [None, None, None, None],                    # rejected (copied the concept: 0, ~30, 90, 3/4 front LEFT)
        'T2b': [None, None, None, 's120'],                 # 0, ~35, 90 (dups of T1), ~120
        'T3': ['s135', 's155', 's180'],
        'E1': ['ea1', 'ea2', 'ea3'], 'W1': ['wa1', 'wa2', 'wa3'],
        'P1': ['pa1', 'pa2', 'pa3', None],                 # reading the pass 0, holding it ~40, offering it 90 (+ a dup 90)
        # (Dec 2, round 5) PG: f1 reach to take at 90 (pb1), f2 ~15 reaching image-LEFT (dropped: HAT f3 is the same
        # reach, more 3/4), f3 tucking the paper into the waist bundle ~30 (pc1). HAT: hat off at the chest 0 / ~20 (pd1-2),
        # f3 the reach at ~20 drawn to image-LEFT, '_flip'ped to reach image-right (pb2). LEAD90 / LEAD45: walking, both
        # fists at the hips, the forward fist is the rope hand (pe1-3 at 90, pf1-3 at ~50; set.json 'hand'; pe4-6 / pf4-6
        # by leg_guide). FIRE: squatting, hands to a pot at knee height 0 / 55 / 140 / 180 (pg), scaled by the hat (brim
        # 187 / 191 raw vs s000 169 / s180 188: x0.94, '_bodyh' 680 / 0.94). Hat brims of the standing sheets at 680 px
        # match s000-s180: no head fix
        'PG_r5': ['pb1', None, 'pc1'],
        'HAT_r5': ['pd1', 'pd2', 'pb2'],
        'LEAD90_r5': ['pe1', 'pe2', 'pe3'],
        'LEAD45_r5': ['pf1', 'pf2', 'pf3'],
        'FIRE_r5': ['pg1', 'pg2', 'pg3', 'pg4'],
        # hand points, cell px (x, y down): pb the open palm; pe / pf the forward (rope) fist at the hip (pe4-6 / pf4-6
        # are the leg_guide repaints of pe1-3 / pf1-3: same silhouette, same point)
        '_hand': {"pb1": [[276, 251]], "pb2": [[296, 269]], "pe1": [[264, 363]], "pe2": [[217, 375]], "pe3": [[230, 373]], "pe4": [[264, 363]], "pe5": [[217, 375]], "pe6": [[230, 373]], "pf1": [[250, 367]], "pf2": [[239, 374]], "pf3": [[211, 372]], "pf4": [[250, 367]], "pf5": [[239, 374]], "pf6": [[211, 372]]},
        '_despill': ['pb', 'pc', 'pd', 'pe', 'pf', 'pg'],                # (r5 cells: the key's green between the fingers)
        '_flip': ['pb2'],
        '_bodyh': {f'pg{i}': 723 for i in (1, 2, 3, 4)},
        '_ref': {'P1': [0, 1, 2], 'PG_r5': [0, 2], 'HAT_r5': [0, 1, 2], 'LEAD90_r5': [0, 1, 2], 'LEAD45_r5': [0, 1, 2]},
        '_seated': 'pg',
        '_faces': {'pd1': 'front', 'pg1': 'front', 'pg4': 'back'},
        '_bearings': {'pa1': 0, 'pa2': 40, 'pa3': 90, 'pb1': 90, 'pb2': 20, 'pc1': 30, 'pd1': 0, 'pd2': 20,
                      **{f'pe{i}': 90 for i in range(1, 7)}, **{f'pf{i}': 50 for i in range(1, 7)},
                      'pg1': 0, 'pg2': 55, 'pg3': 140, 'pg4': 180},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_legswap': {'ea4': ('E1', 0, {}), 'ea5': ('E1', 1, {}), 'ea6': ('E1', 2, {'cross': True})},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6']},
        '_notes': ['the waist bundle flips side in the back views (Flow, minor)',
                   'ea: 3 Flow + 3 leg_swap; wa: 3 Flow frames (the swap muddied the 3/4 front legs)',
                   'round 5: pb reach to take, open palm up (pb1 90, pb2 ~20 mirrored from an image-left reach); pc1 tucking the pass into the bundle (~30); pd hat off at the chest (0 / 20); pe / pf leading a carabao, 6-frame walk cycles at 90 / ~50 (rope fist in set.json hand); pg squatting at a fire (0 / 55 / 140 / 180), poses.seated = pg'],
    },
    'ba_woman': {
        'T3': ['s145', None, 's180'],                      # ~145, ~150 (nearly the same: dropped), 180
        # (Dec 2, round 6) T1 0 / ~20 / ~30, T2 ~25 (dup of T1's 20: dropped) / 90 / ~150 (dup of s145: dropped). Empty
        # hands, no child. The set-wide head k 0.81 applies (Flow ~6.2 heads to the chin -> ~7.4); renormalised on the
        # old stands only, so every earlier cell keeps its size
        'T1_r6': ['s000', 's020', 's030'],
        'T2_r6': [None, 's090', None],
        '_renorm_cells': ['s145', 's180'],
        'E1c': ['ea1', 'ea2', 'ea3'],                      # profile walk carrying the sick child (frames 2-3 similar)
        'W1b': ['wa1', 'wa2', 'wa3', 'wa4'],               # 4 figures: 3/4 front walk ~45 with a bundle on her head
        # (Dec 2, round 5) FIRE seated on the ground (f1 cross-legged, f2-f4 on the heels), a sleeping child on the left
        # arm (drawn as a toddler in a grey shirt; hidden behind her on f3 / f4): 0 / 40 / 150 / 180 (pa, one sheet scale
        # from the head width vs W45 / W90: x1.0, '_bodyh' 640). W90 / W45 the long-skirt walks, hands gathering the
        # skirt, both ankles clear: pb1-3 at 90, pc1-3 at ~42, pb4-6 / pc4-6 by leg_guide. SICK the slow profile walk
        # with the child high on her chest: pd1-3 at 90 (grey shirt, no cloth, no hanging arm). The walks are p groups so
        # the scenes' ea (child) / wa (bundle) kits stay as they are
        'FIRE_r5': ['pa1', 'pa2', 'pa3', 'pa4'],
        'W90_r5': ['pb1', 'pb2', 'pb3'],
        'W45_r5': ['pc1', 'pc2', 'pc3'],
        'SICK_r5': ['pd1', 'pd2', 'pd3'],
        '_despill': ['pa', 'pb', 'pc', 'pd'],                # (r5 cells: the key's green between the fingers)
        '_ref': {'W90_r5': [0, 2], 'W45_r5': [0, 1, 2], 'SICK_r5': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 40, 'pa3': 150, 'pa4': 180, **{f'pb{i}': 90 for i in range(1, 7)},
                      **{f'pc{i}': 42 for i in range(1, 7)}, 'pd1': 90, 'pd2': 90, 'pd3': 90},
        '_faces': {'pa1': 'front', 'pa4': 'back'},
        '_seated': 'pa',
        '_bodyh': {**{f'wa{i}': 602 for i in (1, 2, 3, 4)},   # (the bundle sits ~75 px over her hair)
                   **{f'pa{i}': 640 for i in (1, 2, 3, 4)}},
        '_height': 640, '_height_m': 1.60,
        '_headscale': 0.81,                                # the concept measured ~6.0 to the neck (ch 10-11 log); no front cell to measure
        '_notes': ['stands 0 / 20 / 30 / 90 (round 6 T1 / T2) + 145 / 180 (T3); no 45 / 67.5 / 112.5 / 135',
                   'walks: ea with the child (3 frames), wa with the bundle (4 frames); skirt: no leg_swap',
                   'round 5: pa seated at a fire with the child (0 / 40 / 150 / 180), poses.seated = pa; pb long-skirt walk 90 and pc 3/4 walk ~42 (6-frame p cycles, frames 4-6 repaint the other leg); pd slow walk carrying the sick child at 90 (3 frames)'],
    },
    'ba_child': {
        'E1': ['ea1', 'ea2', 'ea3'],                       # a girl walking, profile R; drawn at adult figure height
        # the far arm and leg in the mannequin's grey -> dark skin (the walk cells only: r5 FIRE is drawn in colour)
        '_recolour': {f'ea{i}': [((71, 67, 64), (112, 76, 50), 24)] for i in (1, 2, 3)},
        # (Dec 2, round 5) FIRE seated, knees drawn up, arms round the shins: 0 / 35 / 140 / 180 (pa), scaled by the
        # head (hair width 122-127 raw vs ea1 81 at 440 px: x0.66, '_bodyh' 667)
        'FIRE_r5': ['pa1', 'pa2', 'pa3', 'pa4'],
        '_despill': ['pa'],
        '_bodyh': {f'pa{i}': 667 for i in (1, 2, 3, 4)},
        '_bearings': {'pa1': 0, 'pa2': 35, 'pa3': 140, 'pa4': 180},
        '_faces': {'pa1': 'front', 'pa4': 'back'},
        '_seated': 'pa',
        '_stand': 'ea1', '_facing': 3,
        '_height': 440, '_height_m': 1.10,                 # a girl of about 7 beside a 1.70 man
        '_notes': ['only a profile walk: no stands (Flow top-up: T1-T3 at least)', 'far limbs recoloured from the mannequin grey',
                   'round 5: pa seated by the fire, knees up (0 / 35 / 140 / 180), poses.seated = pa'],
    },
    # ---- ch 12: Pennsylvania 1777, the Liberty Bell lowered and carted away (concepts ~7.4-7.5 heads to the brim, one
    # scale). The rope-pull cells get <cell>n.png with the drawn rope erased ('_rope'; fists in set.json 'fist')
    'pa77_farmer': {
        'T1': ['s000', 's035', None],                      # 0, ~35, 90 (+ a stray hat; T2's profile is used)
        'T1b': [None, None, None],                         # 0, ~40, ~45: nothing new beside T1's 35
        'T2': [None, 's090', None, 's125'],                # ~45, 90, 90 (dup), ~125
        'T3': ['s135', 's160', 's180'],                    # figs 1-2 drawn facing image-LEFT: flipped
        'G1': ['ga1', None, 'ga2'],                        # frame 2 crouched and small: dropped; ga3-4 mirrored
        'W1': ['wa1', 'wa2', 'wa3'], 'E1': ['ea1', 'ea2', 'ea3'], 'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P1': ['pa1', 'pa2', 'pa3'],                       # rope pull: 0, 45, 90 (ropes run off the top edge)
        'P2': ['pa4', 'pa5', 'pa6'],                       # rope pull: 135, 180, ~22
        # (Dec 2, round 4) P4 the rope pay-out cycle at 90, 4 frames hand over hand (fists high > upper hand reaching
        # down > crossed > lower fist takes the weight): a pb cycle group, stepped by the hook without a fade. Drawn
        # rope tails below the fists kept (nothing above to erase). P5b (the redo; P5_r4 rejected) kneeling, palms down
        # at knee height: ~40, ~75, ~130 (pc). P3 walking away with an armful of straw, ~145: 3 frames as a pd cycle.
        # Scaled by '_bodyh' (the sheet's standing height, so the default pose scale of pa1-6 is untouched; kneel: one
        # sheet scale, head at 0.74 of standing). Hat brims at 680: P4 112 vs s090 117 / ea1 113, P3 110 vs s135 111 /
        # ha1 114: on the set's scale, no head fix
        'P4_r4': ['pb1', 'pb2', 'pb3', 'pb4'],
        'P5b_r4': ['pc1', 'pc2', 'pc3'],
        'P3_r4': ['pd1', 'pd2', 'pd3'],
        # (Dec 2, round 6) P3b180 the straw carry walking straight away (180): pe1-3 + mirrors pe4-6 (the armful is
        # symmetric). One sheet scale, '_bodyh' 643 (its standing height); hat at 680 matches s180 / fa1: no head fix
        'P3b180_r6': ['pe1', 'pe2', 'pe3'],
        '_bodyh': {'pb1': 662, 'pb2': 662, 'pb3': 662, 'pb4': 662, 'pc1': 792, 'pc2': 792, 'pc3': 792,
                   'pd1': 604, 'pd2': 604, 'pd3': 604, 'pe1': 643, 'pe2': 643, 'pe3': 643},
        '_flip': ['s135', 's160'],
        '_ref': {'E1': [0, 2], 'H1': [0, 2]},              # (E1 #2 down and H1 #2 a deep lunge keep the sheet's scale)
        '_mirror': {'ga3': 'ga1', 'ga4': 'ga2', 'fa4': 'fa1', 'fa5': 'fa2', 'fa6': 'fa3', 'pe4': 'pe1', 'pe5': 'pe2', 'pe6': 'pe3'},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pa4': 135, 'pa5': 180, 'pa6': 22, **{f'pe{i}': 180 for i in range(1, 7)},
                      'pb1': 90, 'pb2': 90, 'pb3': 90, 'pb4': 90, 'pc1': 40, 'pc2': 75, 'pc3': 130,
                      'pd1': 145, 'pd2': 145, 'pd3': 145},
        '_faces': {'pa5': 'back', **{f'pe{i}': 'back' for i in range(1, 7)}},
        '_rope': ['pa1', 'pa2', 'pa3', 'pa4', 'pa5', 'pa6'],
        '_walks': {'walk_toward': ['ga1', 'ga2', 'ga3', 'ga4']},
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['pa rope pull (pa*n = rope erased above the fists, fists in set.json)', 'ga: G1 #1, #3 + mirrors (#2 crouched, dropped); fa4-6 mirrored',
                   'wa / ea / ha: 3 Flow frames (leg_swap cannot split the breeches: far leg barely darker)',
                   'round 4: pb rope pay-out cycle at 90 (pb1-pb4, hand over hand; drawn rope tails below the fists); pc kneeling, palms down at knee height (40 / 75 / 130); pd straw carry walking away ~145 (3 frames, legs change little: pd1 pd2 pd3 pd2)',
                   'round 6: pe straw carry walking straight away 180 (pe1-3 + mirrored pe4-6)'],
    },
    'pa77_hand': {
        'P1': ['pa1', 's030', 'pa2', 'pa3'],               # rope pull 0 (one hand), STANDING ~30 (no rope), rope ~45, rope 90
        'P2': ['pa4', 'pa5', 'pa6'],                       # rope pull ~135, 180 (both drawn ~20 % small and slim), ~60
        '_ref': {'P1': [1]},
        '_cellscale': {'pa4': 1.22, 'pa5': 1.22},
        # (Dec 2, round 4) P3 the pay-out cycle at ~80, 4 frames (fists together > rear hand reaching forward > crossed >
        # front hand takes the rope): pb, scaled by '_bodyh' (sheet height). Hat at 680: 113 vs s030 120: no head fix
        'P3_r4': ['pb1', 'pb2', 'pb3', 'pb4'],
        '_bodyh': {'pb1': 666, 'pb2': 666, 'pb3': 666, 'pb4': 666},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pa4': 135, 'pa5': 180, 'pa6': 60,
                      'pb1': 80, 'pb2': 80, 'pb3': 80, 'pb4': 80},
        '_faces': {'pa5': 'back'},
        '_rope': ['pa1', 'pa2', 'pa3', 'pa4', 'pa5', 'pa6'],
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8, '_front': 's030',
        '_notes': ['one stand (~30, from P1); pa rope pull 0-180 (pa*n = rope erased); pa4/pa5 scaled up 1.22 (still slimmer)',
                   'round 4: pb rope pay-out cycle at ~80 (pb1-pb4, hand over hand; short drawn rope tail between the fists)',
                   'Flow top-ups: T1-T3 if he is seen standing or walking'],
    },
    'pa77_elder': {
        'P1': [None, 'pa1', 'pa2'],                        # kneeling with the lantern: 0 (stretched tall: dropped), 45, 90
        # (Dec 2, round 4) standing, the lantern hanging from the near hand at knee height: ~30, 90, ~150, filed as the
        # set's STANDS (he always holds the lantern). Scaled by the sheet height ('_bodyh' 682); head fix k 0.9 on this
        # sheet only (~6.2 heads to the tricorne's top -> ~6.8, ~7.2 to the skull), renormalised per k so pa1 / pa2 keep
        # their size (stand = s030 at 680 px, as stand_h 680 was before: the kneel cards size as before)
        'PL_r4': ['s030', 's090', 's150'],
        '_bodyh': {'pa1': 818, 'pa2': 818, 's030': 682, 's090': 682, 's150': 682},   # (kneel: head at ~0.74 of his height)
        '_bearings': {'pa1': 45, 'pa2': 90},
        '_headscale_src': {'PL_r4': 0.9}, '_renorm': 'per_k',
        '_facing': 3,
        '_height': 680, '_height_m': 1.70,
        '_notes': ['pa kneeling with the lantern (45, 90); stands s030 / s090 / s150 = round 4 PL, standing, lantern low in the near hand',
                   'the kneel cells head reads smaller than the PL stands (drawn so; left as is: ch12 uses pa2)',
                   'Flow top-ups: kneel at 0 / 135, a walk'],
    },
    'pa77_driver': {
        'T2': ['s000', 's045', 's090', 's150'],            # 4 figures (concept layout copied), whip in hand
        '_height': 680, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 6.8,
        '_notes': ['a 4-bearing turnaround only (0 / 45 / 90 / 150): no walks (he drives the wagon)'],
    },
    # ---- ch 9: the Boxers (Dec 2, round 7; log ep3/scenes/TOPUPS_R7_LOG.md). boxer00 the young Boxer (red headband, blue
    # jacket, red sash, spear): A1 stands 0 / ~25 / 90; E1 the profile march, spear sloped on the near shoulder (contact /
    # down / passing, one half-cycle: the legs read alike, so the 3 frames loop); drill poses pa1 horse stance, spear level
    # (P1 f1), pa2 lunge with the spear thrust level (P2 f1), pa3 spear raised overhead (P2 f2), pa4 knee raised, spear
    # upright (P1 f3), numbered in drill order. P1 f2 is REJECTED: f1's spear tip ran into f2's sleeve and f2's spear into
    # f3's leg, so P1 is read from a hand-cleaned copy (P1h: f2 painted out, f1's blade kept to its point) in
    # ep3/cards_scan/boxer_sheets/. Every sheet is drawn at one scale (headband widths 91-108 px raw, body 652-668): one
    # factor for every cell ('_bodyh' 663 = the A1 stands' head-top-to-sole, so the spear above the head is not counted)
    'boxer00': {
        'A1': ['s000', 's025', 's090'],
        'E1': ['ea1', 'ea2', 'ea3'],
        'P1': ['pa1', 'pa4'],
        'P2': ['pa2', 'pa3'],
        '_srcdir': 'ep3/cards_scan/boxer_sheets',
        '_src': {'A1': 'boxer_A1_r7', 'E1': 'boxer_E1_r7', 'P1': 'boxer_P1h_r7', 'P2': 'boxer_P2_r7'},
        '_bodyh': {c: 663 for c in ('s000', 's025', 's090', 'ea1', 'ea2', 'ea3', 'pa1', 'pa2', 'pa3', 'pa4')},
        '_bearings': {'pa1': 30, 'pa2': 80, 'pa3': 80, 'pa4': 90},
        '_despill': ['s0', 's9', 'ea', 'pa'],
        '_facing': 3, '_stand': 's000',
        '_height': 680, '_height_m': 1.70,
        '_notes': ['stands 0 / 25 / 90 only (A1); ea profile march, one half-cycle (contact, down, passing) looped: no opposite-leg frames',
                   'pa drill poses in drill order: pa1 horse stance (~30, head in profile), pa2 lunge thrust, pa3 spear raised, pa4 knee raised (90)',
                   'P1 f2 rejected; P1 cut from a hand-cleaned copy (f1 spear tip ran into f2)'],
    },
    # boxer00b the older Boxer (grey queue, brown vest, white shirt, black trousers, broadsword): A1 f1 front (s000), f2 /
    # f3 a profile walk with the sword on the shoulder (ea1 / ea2: two frames, near-identical legs, so not a true cycle).
    # f3's trousers were drawn dark grey (~50) against f2's near-black (~30): recoloured to f2's so the pair doesn't flicker
    'boxer00b': {
        'A1': ['s000', 'ea1', 'ea2'],
        '_srcdir': 'ep3/cards_scan/boxer_sheets',
        '_src': {'A1': 'boxer2_A1_r7'},
        '_bodyh': {'s000': 659, 'ea1': 659, 'ea2': 659},
        '_recolour': {'ea2': [((50, 50, 49), (30, 30, 30), 24)]},
        '_despill': ['s0', 'ea'],
        '_facing': 3, '_stand': 's000',
        '_walks': {'walk_side': ['ea1', 'ea2']},
        '_height': 680, '_height_m': 1.68,
        '_notes': ['one stand (0); ea a 2-frame profile walk, sword on the shoulder, legs nearly the same in both: use as a still or far off',
                   'ea2 trousers recoloured to the near-black of ea1'],
    },
})
