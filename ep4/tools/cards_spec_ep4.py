# Which figure of each Ep 4 Flow sheet becomes which card cell (left to right; None = not used), for
# ep4/tools/cut_cards_ep4.py (the Ep 3 cutter, unchanged). Read off ep4/cards_scan/_<id>.png (Dec 4). Conventions as
# ep3/tools/cards_spec_ep3.py: T1-T3 -> s000..s180 (facing v3), G1 ga, W1 wa, E1 ea, H1 ha, F1 fa, poses pa/pb/...
#
# SET 11 (Haiti, June 1917). The lawmaker folder holds two men (A frock coat, B blue three-piece): cut as two sets via
# '_src' (code -> sheet name). The officer (Butler) has back views only (T3, F1g, H1g, P1-P3): never a front cell.
#
# Back walks with something in ONE hand (officer F1g: the paper grip in the right hand; gendarme F1: rifle on the right
# shoulder; lawmaker B F1: papers in the right hand) are NOT mirrored for frames 4-6 (that would swap the hand): Flow
# drew frame 1 and frame 3 as the opposite contacts, so the cycle is 1-2-3-2 (walk_away, 4 cells).

_SP = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/flow/in/sprites/'


def _src(prefix, codes):
    return {c: f'{prefix}_{c}' for c in codes}


SPEC = {
    'ep4_officer': {
        'T3': ['s135', 's157', 's180'],            # 135 shows ear + cheek edge: the hook must never pick it (scenes check)
        'F1g': ['fa1', 'fa2', 'fa3'],              # back walk, right hand in an empty pinch grip at the hip
        'H1g': ['ha1', 'ha2', 'ha3'],              # 3/4 back (~150), same grip; frame 3 drawn near straight-back
        'P1': ['pa1', 'pa2', 'pa3'],               # paper at the side 135 / 157.5 / 180 (paper drawn: painted out -> P1e later)
        'P2': ['pb1', 'pb2', 'pb3'],               # unfolding at the belt 135 / 157.5 / 180
        'P3': ['pc1', 'pc2', 'pc3'],               # open sheet at the chest 135 / 157.5 / 180
        '_ref': {'P1': [0, 1, 2], 'P2': [0, 1, 2], 'P3': [0, 1, 2]},
        '_bearings': {'pa1': 135, 'pa2': 157.5, 'pa3': 180, 'pb1': 135, 'pb2': 157.5, 'pb3': 180,
                      'pc1': 135, 'pc2': 157.5, 'pc3': 180},
        '_faces': {'pa3': 'back', 'pb3': 'back', 'pc3': 'back'},
        '_walks': {'walk_away': ['fa1', 'fa2', 'fa3', 'fa2'], 'walk_away34': ['ha1', 'ha2', 'ha3', 'ha2']},
        '_height': 960, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['back views only (Butler): T3 135/157/180, F1g, H1g, P1-P3 (all 135-180)',
                   'walk_away 1-2-3-2 (F1g frames 1 and 3 are opposite contacts; mirroring would move the grip hand)',
                   'walk_away34 1-2-3-2 (leg_guide rejected: blotchy trousers, dark grip hand); ha3 drawn a shade darker (Flow)', 'hand grips: ep4/tools/officer_grips.py (set.json hand)'],
    },
    'ep4_gendarme': {
        'T1': ['s000', 's022', 's045'],
        'T2': [None, 's067', 's090', 's112'],      # 4 figures: ~55 (dropped), 67.5, 90, 112.5
        'T3': ['s135', 's157', 's180'],
        'E1': ['ea1', 'ea2', 'ea3'], 'W1': ['wa1', 'wa2', 'wa3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # rifle at rest 0 / 45 / 90
        'P2': ['pb1', 'pb2', 'pb3'],               # open hand toward a door 0 / 45 / 90 (the spec's "P1 gesture")
        'P3': ['pc1', 'pc2', 'pc3'],               # pulling a door: reach, pull, fist at hip (3/4, ~30-45)
        '_ref': {'P1': [0, 1, 2], 'P2': [0, 1, 2], 'P3': [0, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 45, 'pb3': 90,
                      'pc1': 30, 'pc2': 40, 'pc3': 45},
        '_walks': {'walk_away': ['fa1', 'fa2', 'fa3', 'fa2'],
                   'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6']},
        '_height': 960, '_height_m': 1.72, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['E1 frame 2 has no rifle drawn (Flow)', 'walk_away 1-2-3-2 (rifle on the right shoulder: no mirror)',
                   'ea / wa: 3 Flow + 3 leg_guide', 'pc door pull is 3/4, not profile (Ellis: stage so it reads)'],
    },
    'ep4_lawmaker_a': {
        '_srcdir': _SP + 'ep4_haiti_lawmaker',
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'G1': ['ga1', 'ga2', 'ga3'], 'W1': ['wa1', 'wa2', 'wa3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # seated writing 0 / 45 / 90 (no chair drawn)
        'P2': ['pb1', 'pb2', 'pb3'],               # seated, head turned 0 / 45 / 90
        'P3': ['pc1', 'pc2', 'pc3'],               # rising 0 / 45 / 90
        'P4': ['pd1', 'pd2', 'pd3'],               # standing, papers to the chest 0 / 45 / 90
        'P6': ['pe1', 'pe2', 'pe3'],               # seated from behind 135 / ~110 / 180
        'P7': ['pf1', 'pf2', 'pf3'],               # seated from behind, head turned over the shoulder 135 / ~110 / 180
        'P8': ['pg1', 'pg2', 'pg3'],               # standing, speaking, right hand raised 0 / 45 / 90
        '_src': _src('ep4_haiti_lawmaker_A', ['T1', 'T2', 'T3', 'G1', 'W1', 'P1', 'P2', 'P3', 'P4', 'P6', 'P7', 'P8']),
        '_ref': {'P4': [0, 1, 2], 'P8': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 45, 'pb3': 90, 'pc1': 0, 'pc2': 45, 'pc3': 90,
                      'pd1': 0, 'pd2': 45, 'pd3': 90, 'pe1': 135, 'pe2': 110, 'pe3': 180,
                      'pf1': 135, 'pf2': 110, 'pf3': 180, 'pg1': 0, 'pg2': 45, 'pg3': 90},
        '_faces': {'pa1': 'front', 'pb1': 'front', 'pc1': 'front', 'pd1': 'front', 'pg1': 'front',
                   'pe3': 'back', 'pf3': 'back'},
        '_seated': 'pa',
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3'},
        '_walks': {'walk_toward': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6']},
        '_height': 960, '_height_m': 1.71, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['man A, frock coat. Seated cells (pa pb pe pf) have no chair drawn: the scene puts a 3D chair in front',
                   'pa2: a tiny pen drawn at 45 (not painted out yet)', 'wa: 3 Flow + 3 leg_guide; ga4-6 mirrored'],
    },
    'ep4_lawmaker_b': {
        '_srcdir': _SP + 'ep4_haiti_lawmaker',
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'G1': ['ga1', 'ga2', 'ga3'], 'W1': ['wa1', 'wa2', 'wa3'], 'H1': ['ha1', 'ha2', 'ha3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P5': ['pg1', 'pg2', 'pg3'],               # from behind, looking back over the shoulder, papers 135 / 157.5 / 180
        'P1': ['pa1', 'pa2', 'pa3'],               # (r3) seated writing 0 / 45 / 90
        'P3': ['pc1', 'pc2', 'pc3'],               # (r3) rising 0 / 45 / 90
        'P6': ['pe1', 'pe2', 'pe3'],               # (r3) seated from behind 135 / ~110 / 180
        '_src': _src('ep4_haiti_lawmaker_B', ['T1', 'T2', 'T3', 'G1', 'W1', 'H1', 'F1', 'P5', 'P1', 'P3', 'P6']),
        '_ref': {'P5': [0, 1, 2]},
        '_bearings': {'pg1': 135, 'pg2': 157.5, 'pg3': 180, 'pa1': 0, 'pa2': 45, 'pa3': 90, 'pc1': 0, 'pc2': 45, 'pc3': 90,
                      'pe1': 135, 'pe2': 110, 'pe3': 180},
        '_faces': {'pg3': 'back', 'pa1': 'front', 'pc1': 'front', 'pe3': 'back'},
        '_mirror': {'ga4': 'ga1', 'ga5': 'ga2', 'ga6': 'ga3'},
        '_walks': {'walk_toward': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],
                   'walk_away34': ['ha1', 'ha2', 'ha3', 'ha2'], 'walk_away': ['fa1', 'fa2', 'fa3', 'fa2']},
        '_height': 960, '_height_m': 1.72, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['man B, blue three-piece (no seated / rising cells: use A mirrored + tinted)',
                   'T2 s067 drawn nearer 50', 'wa / ha: 3 Flow + 3 leg_guide; ga4-6 mirrored; walk_away 1-2-3-2'],
    },
    'ep4_lawmaker_c': {
        '_srcdir': _SP + 'ep4_haiti_lawmaker',
        # (r3) man C: black frock coat, grey beard, striped trousers. T1 drawn at ~20 / 35 / 40 (Flow's swap layout), filed at those bearings
        'T1': ['s020', 's035', 's040'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # seated writing 0 / 45 / 90
        'P3': ['pc1', 'pc2', 'pc3'],               # rising 0 / 45 / 90
        'P6': ['pe1', 'pe2', 'pe3'],               # seated from behind 135 / ~110 / 180
        'P7': ['pf1', 'pf2', 'pf3'],               # seated from behind, head turned back 135 / ~110 / 180
        '_src': _src('ep4_haiti_lawmaker_C', ['T1', 'T2', 'T3', 'P1', 'P3', 'P6', 'P7']),
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pc1': 0, 'pc2': 45, 'pc3': 90, 'pe1': 135, 'pe2': 110, 'pe3': 180,
                      'pf1': 135, 'pf2': 110, 'pf3': 180},
        '_faces': {'pa1': 'front', 'pc1': 'front', 'pe3': 'back', 'pf3': 'back'},
        '_height': 960, '_height_m': 1.71, '_headscale': 0.97, '_headtarget': 7.2,
        '_notes': ['man C (black frock coat, grey beard, striped trousers); Flow note said ~6.0-6.5 heads; head_fix measure (s020) 7.4-7.8 vs man A 7.85: heads scaled to match A (k 0.94-0.97)',
                   'seated cells have no chair drawn; no walks (seated / rising / standing only)'],
    },
    'ep4_lawmaker_d': {
        '_srcdir': _SP + 'ep4_haiti_lawmaker',
        # (r3) man D: pale linen suit, glasses, red tie. T1 drawn at ~20 / 35 / 40 (Flow's swap layout), filed at those bearings
        'T1': ['s020', 's035', 's040'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # seated writing 0 / 45 / 90
        'P3': ['pc1', 'pc2', 'pc3'],               # rising 0 / 45 / 90
        'P6': ['pe1', 'pe2', 'pe3'],               # seated from behind 135 / ~110 / 180
        'P7': ['pf1', 'pf2', 'pf3'],               # seated from behind, head turned back 135 / ~110 / 180
        '_src': _src('ep4_haiti_lawmaker_D', ['T1', 'T2', 'T3', 'P1', 'P3', 'P6', 'P7']),
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pc1': 0, 'pc2': 45, 'pc3': 90, 'pe1': 135, 'pe2': 110, 'pe3': 180,
                      'pf1': 135, 'pf2': 110, 'pf3': 180},
        '_faces': {'pa1': 'front', 'pc1': 'front', 'pe3': 'back', 'pf3': 'back'},
        '_height': 960, '_height_m': 1.71, '_headscale': 0.94, '_headtarget': 7.2,
        '_notes': ['man D (pale linen suit, glasses, red tie); Flow note said ~6.0-6.5 heads; head_fix measure (s020) 7.4-7.8 vs man A 7.85: heads scaled to match A (k 0.94-0.97)',
                   'seated cells have no chair drawn; no walks (seated / rising / standing only)'],
    },
    'ep4_lawmaker_e': {
        '_srcdir': _SP + 'ep4_haiti_lawmaker',
        # (r3) man E: brown three-piece, moustache, watch chain. T1 drawn at ~20 / 35 / 40 (Flow's swap layout), filed at those bearings
        'T1': ['s020', 's035', 's040'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # seated writing 0 / 45 / 90
        'P3': ['pc1', 'pc2', 'pc3'],               # rising 0 / 45 / 90
        'P6': ['pe1', 'pe2', 'pe3'],               # seated from behind 135 / ~110 / 180
        'P7': ['pf1', 'pf2', 'pf3'],               # seated from behind, head turned back 135 / ~110 / 180
        '_src': _src('ep4_haiti_lawmaker_E', ['T1', 'T2', 'T3', 'P1', 'P3', 'P6', 'P7']),
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pc1': 0, 'pc2': 45, 'pc3': 90, 'pe1': 135, 'pe2': 110, 'pe3': 180,
                      'pf1': 135, 'pf2': 110, 'pf3': 180},
        '_faces': {'pa1': 'front', 'pc1': 'front', 'pe3': 'back', 'pf3': 'back'},
        '_height': 960, '_height_m': 1.71, '_headscale': 0.95, '_headtarget': 7.2,
        '_notes': ['man E (brown three-piece, moustache, watch chain); Flow note said ~6.0-6.5 heads; head_fix measure (s020) 7.4-7.8 vs man A 7.85: heads scaled to match A (k 0.94-0.97)',
                   'seated cells have no chair drawn; no walks (seated / rising / standing only)'],
    },
    # ---------------------------------------------------------------- SET 4/5 (Culebra Cut, pay car, the towns; Dec 4)
    'ep4_canal_worker': {
        # West Indian canal worker (felt hat, rust shirt, rolled sleeves, dark trousers). T1 has 5 figures: 0 / 22 / 45 /
        # 90 / back (the back one dropped: T3 has it). No T2 sheet: 67 / 112 fall back to 45 / 90 / 135.
        'T1': ['s000', 's022', 's045', 's090', None], 'T3': ['s135', 's157', 's180'],
        'E1': ['ea1', 'ea2', 'ea3'],               # side walk, facing right (frames 4-6: leg_guide)
        'P1': ['pa1', 'pa2', 'pa3'],               # digging: foot on the blade / scoop / throw (a real shovel drawn)
        'P2': ['pb1', 'pb2', 'pb3'],               # pick swing: raised / mid / down (the pick is NOT drawn)
        'P3': ['pc1', 'pc2', 'pc3'],               # hat in hands, bare head 0 / 45 / 90 (the pay line)
        'P4': ['pd1', 'pd2', 'pd3'],               # open-hand gesture 0 / 45 / 90
        'P5': ['pe1', 'pe2', 'pe3'],               # (round 2) pick swing WITH the pick: raised / mid / down (P5 = copy of
                                                   # ep4_canal_worker2/sprite_ep4_canal_worker_P2_pick.jpg)
        '_ref': {'P3': [0, 1, 2], 'P4': [0, 1, 2]},
        '_bearings': {'pa1': 70, 'pa2': 75, 'pa3': 80, 'pb1': 20, 'pb2': 50, 'pb3': 70, 'pc1': 0, 'pc2': 45, 'pc3': 90,
                      'pd1': 0, 'pd2': 30, 'pd3': 80, 'pe1': 20, 'pe2': 50, 'pe3': 70},
        '_faces': {'pc1': 'front', 'pd1': 'front'},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6']},
        '_height': 960, '_height_m': 1.70, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['one man for every worker: tint / mirror variants in the scenes (spec Q1)',
                   'ea: 3 Flow + 3 leg_guide', 'P2 hands empty (no pick drawn)'],
    },
    'ep4_goldroll_k': {
        '_srcdir': _SP + 'ep4_goldroll',
        # gold-roll clerk: straw boater, white shirt, dark vest, arm bands. T2 drawn ~40 / 90 / ~135, T3 ~160 / ~160 / 180
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's135'], 'T3': [None, 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # counting coins into the open hand 0 / 45 / 90
        '_src': _src('ep4_goldroll_K', ['T1', 'T2', 'T3', 'P1']),
        '_ref': {'P1': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90},
        '_faces': {'pa1': 'front'},
        '_height': 960, '_height_m': 1.75, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['contact note: 6.7 heads to the hat top (bare ~8): no head fix needed'],
    },
    'ep4_goldroll_f': {
        '_srcdir': _SP + 'ep4_goldroll',
        # gold-roll foreman: pith helmet, khaki, braces, laced boots
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's135'], 'T3': [None, 's157', 's180'],
        'P2': ['pb1', 'pb2', 'pb3'],               # pointing 0 / 45 / 90
        '_src': _src('ep4_goldroll_F', ['T1', 'T2', 'T3', 'P2']),
        '_ref': {'P2': [0, 1, 2]},
        '_bearings': {'pb1': 0, 'pb2': 45, 'pb3': 90},
        '_faces': {'pb1': 'front'},
        '_height': 960, '_height_m': 1.76, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['contact note: 6.3 heads to the helmet top (bare ~8): no head fix needed'],
    },
    # ---------------------------------------------------------------- SET 6 (Miraflores Locks, 1914 and 1999; Dec 4)
    # The ep4_official1999 folder holds three people: the US official (T1-T3, dark suit), a US Navy sailor in whites at
    # the halyard (P1) and a Panamanian official in a tan suit at the halyard (P2): cut as three sets. No rope is drawn
    # (fists only): the 3D halyard starts at the recorded fist point (set06_anchors.py writes set.json 'fist').
    'ep4_official1999': {
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        '_height': 960, '_height_m': 1.78, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['US official 1999, dark suit (T sheets only); contact note: about 7.2 heads'],
    },
    'ep4_sailor1999': {
        '_srcdir': _SP + 'ep4_official1999',
        'P1': ['pa1', 'pa2', 'pa3'],               # halyard pull: both fists up (front) / hand over hand (3/4 right) x2
        '_src': _src('ep4_official1999', ['P1']),
        '_ref': {'P1': [1, 2]},                    # the 3/4 figures: top fist at about head height = standing height
        '_bearings': {'pa1': 0, 'pa2': 60, 'pa3': 75},
        '_faces': {'pa1': 'front'},
        '_height': 960, '_height_m': 1.76, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['US Navy sailor in whites at the halyard (P1 only, no stand)', 'no rope drawn: 3D halyard from the fist'],
    },
    'ep4_panama1999': {
        '_srcdir': _SP + 'ep4_official1999',
        'P2': ['pa1', 'pa2', 'pa3'],               # halyard pull: both fists up (front) / hand over hand (3/4 right) x2
        '_src': _src('ep4_official1999', ['P2']),
        '_ref': {'P2': [1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 60, 'pa3': 75},
        '_faces': {'pa1': 'front'},
        '_height': 960, '_height_m': 1.75, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['Panamanian official in a tan suit at the halyard (P2 only, no stand)', 'no rope drawn: 3D halyard from the fist'],
    },
    # ---------------------------------------------------------------- SET 1 (the Oregon in the Strait of Magellan; Dec 4)
    # The ep4_sailor98 folder holds two men: the lookout L (pea coat, flat cap) and the stoker S (singlet, neckerchief,
    # a REAL coal shovel drawn). Cut as two sets. The stoker is barefoot in the drawing: scenes hide the feet (coal heap).
    'ep4_lookout': {
        '_srcdir': _SP + 'ep4_sailor98',
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's135'], 'T3': [None, 's157', 's180'],
        'P2': ['pa1', 'pa2', 'pa3'],               # binoculars up 0 / 45 / 90 (hands drawn curled and empty)
        'P3': ['pc1', 'pc2', 'pc3'],               # Dec 7 Flow F1: from behind, binoculars DRAWN at the eyes (~150 / ~165 / 180)
        '_src': _src('ep4_sailor98_L', ['T1', 'T2', 'T3', 'P2', 'P3']),
        '_ref': {'P2': [0, 1, 2], 'P3': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pc1': 150, 'pc2': 165, 'pc3': 180},
        '_faces': {'pa1': 'front'},
        '_height': 960, '_height_m': 1.74, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['lookout 1898 (pea coat, flat cap). T2 drawn ~60 / 90 / ~135; T3 first figure (~150) dropped',
                   'no back view with binoculars (SET 1 spec Flow F1): s01_03 uses s157 / s180'],
    },
    'ep4_stoker_s': {
        '_srcdir': _SP + 'ep4_sailor98',
        'P1a': ['pa1', 'pa2', 'pa3'],              # 45 to the lens: dig / loaded / throw (shovel and coal drawn)
        'P1b': ['pb1', 'pb2', 'pb3'],              # profile: dig / loaded / throw
        '_src': _src('ep4_sailor98_S', ['P1a', 'P1b']),
        '_ref': {'P1a': [2], 'P1b': [2]},          # the throw figure: the most upright (about 0.93 of standing height)
        '_bearings': {'pa1': 45, 'pa2': 45, 'pa3': 45, 'pb1': 90, 'pb2': 90, 'pb3': 90},
        '_height': 960, '_height_m': 1.62, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['stoker 1898, shovel drawn (Dec 4 redo). No standing cell: the throw figure is the height reference',
                   'barefoot in the drawing: hide the feet behind coal / a floor plate lip'],
    },
    # ---------------------------------------------------------------- canal round 2 (Dec 4): workers B and C
    'ep4_canal_worker_b': {
        '_srcdir': _SP + 'ep4_canal_worker2',
        # older man: flat cap, grey beard, cream collarless shirt, braces, patched trousers
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's135'], 'T3': [None, 's157', 's180'],
        'W1': ['wa1', 'wa2', 'wa3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # holding his pay envelope 0 / 45 / 90
        '_src': _src('ep4_canal_worker2_B', ['T1', 'T2', 'T3', 'W1', 'P1']),
        '_ref': {'P1': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90},
        '_faces': {'pa1': 'front'},
        '_walks': {'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6']},
        '_height': 960, '_height_m': 1.68, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['wa: 3 Flow + 3 leg_guide'],
    },
    'ep4_canal_worker_c': {
        '_srcdir': _SP + 'ep4_canal_worker2',
        # young man: wide straw hat, white singlet, khaki trousers
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's135'], 'T3': [None, 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # leaning on a shovel 0 / 45 / 90
        'P2': ['pb1', 'pb2', 'pb3'],               # envelope open, coins in the palm 0 / 45 / 90
        '_src': _src('ep4_canal_worker2_C', ['T1', 'T2', 'T3', 'P1', 'P2']),
        '_ref': {'P1': [0, 1, 2], 'P2': [0, 1, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 45, 'pb3': 90},
        '_faces': {'pa1': 'front', 'pb1': 'front'},
        '_height': 960, '_height_m': 1.72, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['no walk drawn'],
    },
    # ---------------------------------------------------------------- SET 2 (Havana 1902) and SET 3 (Colon 1903); Dec 12
    'ep4_cuban_crowd': {
        # twelve people, one pose each (CR1 / CR2 front three-quarter, CR3 backs of three of them, CR4 / CR5 six more backs)
        'CR1': ['pa1', 'pa2', 'pa3'], 'CR2': ['pb1', 'pb2', 'pb3'], 'CR3': ['pc1', 'pc2', 'pc3'],
        'CR4': ['pd1', 'pd2', 'pd3'], 'CR5': ['pe1', 'pe2', 'pe3'],
        '_ref': {'CR1': [1], 'CR2': [2], 'CR3': [1], 'CR4': [0], 'CR5': [1]},
        '_bearings': {'pa1': 20, 'pa2': 35, 'pa3': 25, 'pb1': 20, 'pb2': 20, 'pb3': 15, 'pc1': 170, 'pc2': 165, 'pc3': 160,
                      'pd1': 170, 'pd2': 180, 'pd3': 180, 'pe1': 165, 'pe2': 180, 'pe3': 180},
        '_height': 960, '_height_m': 1.70, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['raised arms: set23_anchors.py writes body_px (head top to feet) for the scale, and the *_d arm-down cells'],
    },
    'ep4_flagparty_u': {
        '_srcdir': _SP + 'ep4_flagparty1902',
        'U_P1': ['pa1', 'pa2', 'pa3'],             # US soldier 1902 hauling: fists high / at the face / at the chest, profile right
        '_src': _src('ep4_flagparty1902', ['U_P1']),
        '_ref': {'U_P1': [1, 2]}, '_bearings': {'pa1': 90, 'pa2': 90, 'pa3': 90},
        '_height': 960, '_height_m': 1.75, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['the drawn rope is erased by set23_anchors.py; fists recorded'],
    },
    'ep4_flagparty_c': {
        '_srcdir': _SP + 'ep4_flagparty1902',
        'C_P1': ['pa1', 'pa2', 'pa3'],             # Cuban man in a pale suit hauling, same phases
        '_src': _src('ep4_flagparty1902', ['C_P1']),
        '_ref': {'C_P1': [1, 2]}, '_bearings': {'pa1': 90, 'pa2': 90, 'pa3': 90},
        '_height': 960, '_height_m': 1.72, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['the drawn rope is erased by set23_anchors.py; fists recorded'],
    },
    'ep4_colombian_soldier': {
        'T1': ['s000', 's022', 's045'], 'T2': [None, 's090', 's135'], 'T3': [None, 's157', 's180'],
        'E1': ['ea1', 'ea2', 'ea3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # seated, rifle across the knees 0 / 45 / 90 (drawn with a thin ink line)
        'P2': ['pb1', 'pb2', 'pb3'],               # shielding the eyes 0 / 30 / 165
        '_ref': {'P2': [0, 2]},
        '_bearings': {'pa1': 0, 'pa2': 45, 'pa3': 90, 'pb1': 0, 'pb2': 30, 'pb3': 165},
        '_faces': {'pa1': 'front', 'pb1': 'front'},
        '_walks': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6']},
        '_height': 960, '_height_m': 1.67, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['conscript, barefoot, pale drill; ea: 3 Flow + 3 leg_guide (white jacket)'],
    },
    # ---------------------------------------------------------------- SETs 7, 8, 10 (the landings; Dec 12)
    'ep4_marine1912': {
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', None],      # T2's third is a back view (~170): dropped
        'T3': ['s135', 's157', 's180'],
        'E1': ['ea1', 'ea2', 'ea3'], 'W1': ['wa1', 'wa2', 'wa3'], 'F1': ['fa1', 'fa2', 'fa3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # stepping down: raised start, step, bent-knee landing (profile)
        'P2': ['pb1', 'pb2', 'pb3'],               # climbing: reach, knee up, pull up (profile, empty fists)
        'P3': ['pc1', 'pc2', 'pc3'],               # seated, rifle upright: 135 / 90 / 180
        '_ref': {'P1': [0], 'P2': [2], 'P3': [0, 1, 2]},
        '_bearings': {'pa1': 90, 'pa2': 90, 'pa3': 90, 'pb1': 90, 'pb2': 90, 'pb3': 90, 'pc1': 135, 'pc2': 90, 'pc3': 180},
        '_faces': {'pc3': 'back'},
        '_walks': {'walk_away': ['fa1', 'fa2', 'fa3', 'fa2'],
                   'walk_side': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'], 'walk': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6']},
        '_height': 960, '_height_m': 1.74, '_headscale': 0.96, '_headtarget': 7.2,
        '_notes': ['Marine 1912-15 (SETs 7, 8, 10)', 'seated cells drawn ~12 % large: landing_kit scales them (SEAT_K)',
                   'walk_away 1-2-3-2 (rifle on the right shoulder: no mirror)'],
    },
    'ep4_bluejacket1912': {
        'T1': ['s000', 's022', 's045'], 'T3': ['s135', 's157', 's180'],
        'F1': ['fa1', 'fa2', 'fa3'],
        'P1': ['pa1', 'pa2', 'pa3'],               # at the tiller from behind (~150 / 180 / 165), rifle not carried
        '_src': {'T1': 'ep4_bluejacket1912_T1', 'T3': 'ep4_bluejacket1912_T3', 'F1': 'ep4_bluejacket1912_F1', 'P1': 'ep4_bluejacket1912_P1_tiller'},
        '_ref': {'P1': [0, 1, 2]},
        '_bearings': {'pa1': 150, 'pa2': 180, 'pa3': 165},
        '_faces': {'pa2': 'back'},
        '_walks': {'walk_away': ['fa1', 'fa2', 'fa3', 'fa2']},
        '_height': 960, '_height_m': 1.72, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['landing-force sailor (whites, leggings, rifle). No profile drawn',
                   'F1 lifts the same (left) foot in all three: landing_sprites.py makes fa4-fa6 with mirrored legs'],
    },
    'ep4_nic_woman': {
        '_srcdir': _SP + 'ep4_nicaragua_townspeople', 'P1': ['pa1', None, None], '_src': {'P1': 'ep4_nicaragua_townspeople_NT1'},
        '_ref': {'P1': [0]}, '_bearings': {'pa1': 20}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.58, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_nic_boy': {
        '_srcdir': _SP + 'ep4_nicaragua_townspeople', 'P1': [None, 'pa1', None], '_src': {'P1': 'ep4_nicaragua_townspeople_NT1'},
        '_ref': {'P1': [1]}, '_bearings': {'pa1': 20}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.3, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_nic_man': {
        '_srcdir': _SP + 'ep4_nicaragua_townspeople', 'P1': [None, None, 'pa1'], '_src': {'P1': 'ep4_nicaragua_townspeople_NT1'},
        '_ref': {'P1': [2]}, '_bearings': {'pa1': 20}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.72, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_ver_woman': {
        '_srcdir': _SP + 'ep4_veracruz_townspeople', 'P1': ['pa1', None, None], '_src': {'P1': 'ep4_veracruz_townspeople_VT1'},
        '_ref': {'P1': [0]}, '_bearings': {'pa1': 180}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.58, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_ver_child': {
        '_srcdir': _SP + 'ep4_veracruz_townspeople', 'P1': [None, 'pa1', None], '_src': {'P1': 'ep4_veracruz_townspeople_VT1'},
        '_ref': {'P1': [1]}, '_bearings': {'pa1': 180}, '_stand': 'pa1',
        '_height': 960, '_height_m': 0.95, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_ver_man': {
        '_srcdir': _SP + 'ep4_veracruz_townspeople', 'P1': [None, None, 'pa1'], '_src': {'P1': 'ep4_veracruz_townspeople_VT1'},
        '_ref': {'P1': [2]}, '_bearings': {'pa1': 180}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.68, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_hai_woman': {
        '_srcdir': _SP + 'ep4_haiti_townspeople', 'P1': ['pa1', None, None], '_src': {'P1': 'ep4_haiti_townspeople_TP1'},
        '_ref': {'P1': [0]}, '_bearings': {'pa1': 180}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.92, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_hai_man': {
        '_srcdir': _SP + 'ep4_haiti_townspeople', 'P1': [None, 'pa1', None], '_src': {'P1': 'ep4_haiti_townspeople_TP1'},
        '_ref': {'P1': [1]}, '_bearings': {'pa1': 180}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.72, '_notes': ['one standing townsperson, one view'],
    },
    'ep4_hai_boy': {
        '_srcdir': _SP + 'ep4_haiti_townspeople', 'P1': [None, 'pa2', 'pa3'], '_src': {'P1': 'ep4_haiti_townspeople_TP2_boy', 'P2': 'ep4_haiti_townspeople_TP1'},
        # pa2 looking ahead-right, pa3 head turned further (figure 1 carries a stray basket smear: use TP1's third as pa1)
        'P2': [None, None, 'pa1'],
        '_ref': {'P1': [1, 2], 'P2': [2]}, '_bearings': {'pa1': 180, 'pa2': 165, 'pa3': 150}, '_stand': 'pa1',
        '_height': 960, '_height_m': 1.32, '_notes': ['boy from behind; pa1 -> pa2 -> pa3 = his head turning to his right'],
    },
    # ---------------------------------------------------------------- SET 6b (the Great White Fleet, Dec 1907; Dec 12)
    'ep4_sailor1907': {
        'T1': ['s000', 's022', 's045'], 'T2': ['s067', 's090', 's112'], 'T3': ['s135', 's157', 's180'],
        'P1': ['pa1', 'pa2', 'pa3'],               # at the rail 90 / 90 / 45, hands forward
        '_ref': {'P1': [0, 1, 2]},
        '_bearings': {'pa1': 100, 'pa2': 90, 'pa3': 45},
        '_height': 960, '_height_m': 1.72, '_headscale': 'auto', '_headtarget': 7.2,
        '_notes': ['sailor 1907 in whites; T2 drawn ~65 / 90 / ~125; P2 (cap wave) not cut',
                   'winter blues: ep4/tools/set06b_blues.py -> c_ep4_sailor1907_blue'],
    },
    'ep4_tr_back': {
        'P1': ['pa1', 'pa2', 'pa3'],               # from behind only: hat on / hat lifting / hat held high
        '_ref': {'P1': [0]},                       # figure 1 with the top hat on: 960 px = man + hat
        '_bearings': {'pa1': 180, 'pa2': 180, 'pa3': 180},
        '_faces': {'pa1': 'back', 'pa2': 'back', 'pa3': 'back'},
        '_height': 960, '_height_m': 1.93, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['Roosevelt from behind ONLY (never a face). No stand cell: scenes scale by pa1 (1.93 m with the silk hat)'],
    },
    'ep4_navyofficer1907': {
        'T3': ['s135', 's157', 's180'],            # the third figure (180) is saluting
        '_height': 960, '_height_m': 1.76, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['naval officer 1907, back views only; s180 has the right hand at the salute'],
    },
    # ---------------------------------------------------------------- SET 9 (Chihuahua 1916; Dec 12). Sheets cleaned
    # by ep4/tools/set09_clean_sheets.py (strays painted out; the oversized rider on E1_10th dropped with figure 2).
    'ep4_cavalry1916': {
        '_srcdir': 'tests/flow_src/ep4_cav_clean',
        'E1': ['ea1', 'ea2', 'ea3'],               # mounted walk, strict profile, facing right
        '_ref': {'E1': [0, 1, 2]},
        '_bearings': {'ea1': 90, 'ea2': 90, 'ea3': 90},
        '_height': 660, '_height_m': 2.45, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['horse and rider, hat top = 2.45 m; native resolution (no upscale); no stand cell'],
    },
    'ep4_cavalry10': {
        '_srcdir': 'tests/flow_src/ep4_cav_clean',
        'E1_10th': ['ea1', 'ea3'],                 # 10th Cavalry trooper: figures 1 and 3 (figure 2 is under the oversized rider)
        '_src': {'E1_10th': 'ep4_cavalry1916_E1_10th'},
        '_ref': {'E1_10th': [0, 1]},
        '_bearings': {'ea1': 90, 'ea3': 90},
        '_height': 790, '_height_m': 2.45, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['two cells only: the walk alternates ea1 / ea3'],
    },
    'ep4_driver1916': {
        '_srcdir': _SP + 'ep4_cavalry1916',
        'D_P1': ['pa1', 'pa2', 'pa3'],             # seated driver: ~120 (3/4 back), 90 profile, 180
        '_src': {'D_P1': 'ep4_cavalry1916_D_P1'},
        '_ref': {'D_P1': [0, 1, 2]},
        '_bearings': {'pa1': 120, 'pa2': 90, 'pa3': 180},
        '_height': 760, '_height_m': 1.36, '_headscale': 1.0, '_headtarget': 7.2,
        '_notes': ['seated: 760 px = 1.36 m seat-to-cap plus legs; no stand cell; wheel and seat not drawn'],
    },
}
