"""Opposite-leg walk frames made by ep3/tools/leg_guide.py from the CUT cells (Dec 1, 2026). Kept out of
cards_spec_ep3.py on purpose: `python ep3/tools/leg_guide.py kits <id ...>` reads this file, and cut_cards_ep3.py runs it
after every cut (after leg_swap.kits), so a re-cut gets its 6-frame walks back.

Per set, per kit:
  src     the Flow cells, frames 1-3 in cycle order (contact, down, passing on the NEAR leg)
  frames  the pose-guide frame (0-2) each was drawn from (default 0, 1, 2)
  out     the cells made: out[i] = swap(src[i])  (the same pose on the other leg)
  cross   per frame: the passing frame's swinging thigh repainted in front (default: profile frame 3 only)
  skin_legs / skirt / near ('lead' | 'trail') / faint / far_ratio: see leg_guide.run_kit
Hand-placed leg strokes per cell: ep3/tools/leg_seeds.json (they replace the guide's seeds; "single": the frame shows
one leg only and serves both halves). WALKS: the set.json walk lists written after the kits; NOTES: walk_notes.
"""


def k3(kit, **kw):
    d = dict(src=[f'{kit}1', f'{kit}2', f'{kit}3'], out=[f'{kit}4', f'{kit}5', f'{kit}6'])
    d.update(kw)
    return d


def six(kit):
    return [f'{kit}{i}' for i in range(1, 7)]


JOBS = {
    'us_vol99': {'ea': k3('ea'), 'wa': k3('wa', faint=True)},     # (W: far legging only a shade darker)
    'marine00': {'ea': k3('ea'), 'wa': k3('wa'), 'ha': k3('ha')},
    'grayson99': {'ea': k3('ea'), 'wa': k3('wa')},                 # (wa: Dec 2, round 2 W1)
    # (pinstripes: k-means would pair stripe with ground, so one colour per leg (k=1): the whole leg scaled, stripes kept)
    'ph99_sol': {'ea': dict(src=['ea1', 'ea2', 'ea3', 'ea4'], frames=[0, 1, 2, 2], out=['ea5', 'ea6', 'ea7', 'ea8'],
                            k=1, cross=[False] * 4),
                 'wa': k3('wa', k=1), 'ha': k3('ha', k=1)},                 # (Dec 2, round 2 W1 / H1)
    # (dark navy on navy: a deeper shadow so the far leg still reads)
    'stoker98': {'ea': k3('ea', far_ratio=0.62), 'wa': k3('wa', far_ratio=0.62), 'ha': k3('ha', far_ratio=0.62)},
    'pa77_farmer': {'ea': k3('ea'), 'wa': k3('wa'), 'ha': k3('ha')},
    # E1 #3 is drawn with the near leg SWINGING (P_fs): its swap is P_ns, and the cycle puts each where it belongs
    'sikh00': {'ea': k3('ea', cross=[False, False, False])},
    # E1b #4 is a second near-leg contact: not used (C_n, down, P_ns + their swaps)
    'porter98_m': {'ea': dict(src=['ea1', 'ea2', 'ea3'], out=['ea5', 'ea6', 'ea7'], skin_legs=True)},
    # (Dec 2, round 5) p-group walk cycles (kept out of the hook's walk kits: the scenes step them): ba_man leading a
    # carabao (pe 90, pf ~50), ba_woman's long-skirt walks (pb 90, pc ~42; hem at mid-calf, bare ankles)
    'ba_man': {'wa': k3('wa', skin_legs=True),
               'pe': k3('pe', view='profile', skin_legs=True, cross=[False, False, True]),
               'pf': k3('pf', view='q_front', skin_legs=True, cross=[False, False, False])},
    'ba_woman': {'pb': k3('pb', view='profile', skin_legs=True, skirt=True, cross=[False, False, True]),
                 'pc': k3('pc', view='q_front', skin_legs=True, skirt=True, cross=[False, False, False],
                 # (pc arms off: with them on, the hand gathering the skirt pulled the whole skirt lighter in pc4)
                           arms=False)},
    'ba_child': {'ea': k3('ea', skin_legs=True, skirt=True)},
    # (replaces the Nov leg_swap ea4-6 / wa3-4: the far leg is barely darker, so the swap barely showed)
    'ph98_manv2': {'ea': k3('ea'), 'wa': dict(src=['wa1', 'wa2'], out=['wa3', 'wa4'])},
    # (Dec 2, round 2) the woman porter: sarong to mid-calf, bare legs, the far leg drawn dark
    # (E1: the far leg is drawn BLACK, another material than the bare near leg: recolour() found no colour pairs, so
    # leg_guide.flat_swap exchanges the two legs' main colours; no normalising of the Flow frames)
    'porter98_w': {'ea': k3('ea', skin_legs=True, skirt=True, flat=True, faint=False, norm=False), 'wa': k3('wa', skin_legs=True, skirt=True)},
    # (Dec 2, round 4) the British marching profile E1_r4: khaki serge + puttees, far leg slightly darker (like sikh00)
    'brit00': {'ea': k3('ea')},
    # (Dec 2, round 6) the relief column's marching profiles (far leg drawn darker), us_c9's rifle-slung march (p group
    # pp, leggings like marine00) and bal_man's carry walk at 90 (p group ph; rolled trousers, bare shins like ba_man pe)
    'jap00': {'ea': k3('ea', nohip=True)},          # (the tunic ends at the crotch: no hip cut in the recolour, else a hard band across the thigh)
    'rus00': {'ea': k3('ea')},
    'us_c9': {'pp': k3('pp', view='profile', cross=[False, False, True])},
    'bal_man': {'ph': k3('ph', view='profile', skin_legs=True, cross=[False, False, True], nohip=True, arms=False)},   # (the shirt hangs to the crotch: no hip cut; arms kept, the near hand is under the bilao)
}

WALKS = {
    'us_vol99': {'walk_side': six('ea'), 'walk': six('wa')},
    'marine00': {'walk_side': six('ea'), 'walk': six('wa'), 'walk_away34': six('ha')},
    'grayson99': {'walk_side': six('ea'), 'walk': six('wa')},
    'ph99_sol': {'walk_side': [f'ea{i}' for i in range(1, 9)], 'walk': six('wa'), 'walk_away34': six('ha')},
    'stoker98': {'walk_side': six('ea'), 'walk': six('wa'), 'walk_away34': six('ha')},
    'pa77_farmer': {'walk_side': six('ea'), 'walk': six('wa'), 'walk_away34': six('ha')},
    'sikh00': {'walk_side': ['ea1', 'ea2', 'ea6', 'ea4', 'ea5', 'ea3'], 'walk': ['ea1', 'ea2', 'ea6', 'ea4', 'ea5', 'ea3']},
    'porter98_m': {'walk_side': ['ea1', 'ea2', 'ea3', 'ea5', 'ea6', 'ea7']},
    'ba_man': {'walk': six('wa')},
    'ba_child': {'walk_side': six('ea'), 'walk': six('ea')},
    'ph98_manv2': {'walk_side': six('ea'), 'walk': ['wa1', 'wa2', 'wa3', 'wa4']},
    'porter98_w': {'walk_side': six('ea'), 'walk': six('wa')},
    'brit00': {'walk_side': six('ea'), 'walk': six('ea')},
    'jap00': {'walk_side': six('ea'), 'walk': six('ea')},
    'rus00': {'walk_side': six('ea'), 'walk': six('ea')},
}

# walk_notes lines that described the old half cycles (containing any of these) are replaced, the rest kept
STALE = ('3 Flow frames', 'Flow frames only', '4 Flow frames as drawn', 'leg_swap', 'Flow frames (', 'by leg_guide')
NOTE = 'walks {kits}: 6-frame cycles, the other leg by leg_guide (pose-guide / hand-seeded leg masks){faint}'
