# Which figure of each Ep 2 Flow sheet becomes which card cell (left to right; None = not used).
# Cell names follow tests/lookdev/cut_sets.py: ta1-3 front / 3-4 front right / side right, tb1-3 3-4 back right / back /
# 3-4 front left, ea = strict profile walk, fa = back walk (or back climb), wa = three-quarter walk, pa = poses.
# Read off ep2/cards_scan/_<id>.png (Nov 27). Skipped frames are off-angle or duplicate views; see FLOW_EP2_SPRITES.md.
# '_faces' (facing audit, Nov 28; ep2/blender/NOTES_facings.md): cells whose drawing faces another way than the cell
# convention (ta2/ta3/tb1, every walk and every pose: image-right; tb3: image-left). The cutter turns these into the
# turn table's flips and into set.json 'faces', which the hook, card_poses ('face') and card_extras (pose_at) honour.
# Further codes: ga = walk straight toward the lens, ha = three-quarter back walk heading image-right (new, for Flow).
SPEC = {
    'garcia': {
        'A1': ['ta1', 'ta2', 'ta3', None, None],          # 4 = profile hat-to-chest (P1 has a cleaner one), 5 = dup side
        'A2': ['tb1', 'tb2', None, 'tb3'],
        'E1_take2': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],   # take 1 has a 3/4 frame
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        'P1': ['pa1', 'pa2', 'pa3'],                      # profile hat to chest (cold open), 3/4 left, writing (ch 10)
        '_faces': {'pa2': 'left'},
    },
    'mambi': {
        'A1': ['ta1', 'ta2', 'ta3', None, None],
        'A2': ['tb1', 'tb2', None, 'tb3'],
        'E1': ['ea1', None, 'ea2', 'ea3', 'ea4'],         # frame 2 turned 3/4
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        'P1': ['pa1', 'pa2', 'pa3'],                      # waiting in the column, resting, kneeling on the ridge
    },
    'mambi2': {
        'A1': ['ta1', 'ta2', 'ta3'],
        'A2': ['tb1', 'tb2', 'tb3'],
        'E1': ['ea1', 'ea2', None, 'ea3', 'ea4'],          # flags overlap: split by the legs. Frame 3 is a 3/4 FRONT view
                                                          # (flag at his side, facing us): dropped (facing audit, Nov 28)
        'P1': ['pa1', 'pa2', 'pa3'],                      # profile flag streaming, 3/4 back to the city, at ease
        '_faces': {'pa1': 'left', 'pa3': 'left'},         # the streaming-flag profile and the at-ease look image-LEFT
    },
    'us_inf': {
        'A1': ['ta1', 'ta2', 'ta3', None],
        'A2': ['tb1', 'tb2', 'tb3'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],         # one consistent three-quarter angle, not profile
        'P1': ['pa1', 'pa2', 'pa3'],                      # port arms, the glance, 3/4 back on guard
        'E2': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],         # Nov 28 Flow: profile march, rifle at right shoulder
        'F1': ['fa1', 'fa2', 'ha1', 'ha2', 'ha3'],         # Nov 28 Flow: frames 1-2 square back, 3-5 turned 3/4 back
        'G1': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6'],   # Nov 28 Flow: marching toward the lens, full cycle
        '_faces': {'tb3': 'right'},                       # A2 fig 4 is a second 3/4 front turned image-RIGHT (not left)
    },
    'roosevelt': {
        'A1': ['ta1', 'ta2', None, 'ta3'],
        'A2': ['tb1', 'tb2', None, 'tb3'],
        'E1': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],         # back climb, revolver raised
        'P1': ['pa1', 'pa2', 'pa3'],                      # climbing and pointing, waving hat, at the top
    },
    'rider': {
        'A1': ['ta1', 'ta2', 'ta3', None],                 # the bolt-action edit
        'A2': ['tb1', 'tb2', None, 'tb3'],
        'E1': [None, None, None, None, None],              # (was ea1-3: only half a stride, 'one foot always behind', Ellis Nov 28)
        'E2': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],   # Nov 28 Flow: one full 6-frame cycle, 3/4 front heading right
        'G1': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6'],   # Nov 28 Flow: walking toward the lens, full cycle
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],         # back climb
        '_faces': {'tb3': 'right'},                       # A2 fig 4 is a 3/4 front turned image-RIGHT (not left)
    },
    'buffalo': {
        'A1': ['ta1', 'ta2', 'ta3'],                       # the bolt-action edit
        'A2': ['tb1', None, 'tb2', 'tb3'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],         # consistent three-quarter angle
        'F1': ['fa1', 'fa2', None, 'fa3', 'fa4'],          # frame 3 turns his head and body to image-LEFT (the rest
                                                          # lean back-right); frame 2 is head-down, kept (audit Nov 28)
        'P1': ['pa1', 'pa2', 'pa3'],                      # advancing uphill, kneeling aiming, at attention
        'G1': ['ga1', 'ga2', 'ga3', 'ga4', 'ga5', 'ga6'],   # Nov 28 Flow: walking toward the lens, full cycle (E2 sheet unused: mixed angles)
    },
    'spanish': {
        'A1': ['ta1', 'ta2', 'ta3', None, None],
        'A2': ['tb1', 'tb2', None, None, 'tb3'],
        'P1': ['pa1', 'pa2', 'pa3'],                      # tower sentry, bayonet advance, leaning on rifle
        '_faces': {'pa3': 'left'},                        # leaning on his rifle, looking down image-LEFT
        'E1': ['ea1', 'ea2', 'ea3', None, 'ea4'],          # Nov 28 Flow: profile march, rifle at the slope; frame 4 turned toward us
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],         # Nov 28 Flow: back march
    },
    'port_off': {
        'P1': ['pa1', 'pa2', 'pa3'],                      # attention, cap-to-chest apology, seated in the boat
    },
    'newsboy': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],         # profile run
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],               # shouting, standing, front page facing us, handing a paper
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],         # Nov 28 Flow: running away from us, papers under his arm
        '_faces': {'pa1': 'left', 'pa4': 'left'},         # shouting and handing the paper are both toward image-LEFT
    },
    'pressman': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'P1': ['pa1', 'pa2', 'pa3', 'pa4'],               # checking a sheet, lifting a bundle, two lever poses (machine bit)
    },
    'proctor': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'P1': ['pa1', 'pa2', 'pa3', 'pa4', 'pa5'],         # reading, speaking, back views reading
    },
    'farm_w': {
        'A2': ['tb2', 'tb1', None, 'ta3', 'ta2'],
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        '_faces': {'ta2': 'left'},                        # her 3/4 front looks image-LEFT (the profile ta3 faces right)
        'A1': ['ta1', None, None, None, None],             # Nov 28 Flow: the square front stand only
        'W1': ['wa1', 'wa2', None, 'wa3', 'wa4'],          # Nov 28 Flow: 3/4 front walk, bundle on head; frame 3 is profile
    },
    'farm_m': {
        'A2': ['tb2', 'tb1', None, 'ta3', 'ta2'],
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        'A1': ['ta1', None, None, None, None],             # Nov 28 Flow: the square front stand only
        'W1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],         # Nov 28 Flow: 3/4 front walk, bedroll and sack
        'E1': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],         # Nov 28 Flow: profile walk
    },
    # extras (Nov 27 night)
    'marti': {
        'P1': ['pa1', 'pa2', None],                       # seated at the crate desk 3/4 back, seated back view; 3 has tent cloth attached
    },
    'orderly': {
        'P1': ['pa1', 'pa2', 'pa3'],                      # carrying a basin, offering a cup, 3/4 back with a blanket
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],          # Nov 28 Flow: turnaround
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],   # Nov 28 Flow: full cycle with the basin, 3/4 heading right
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5', 'fa6'],   # Nov 28 Flow: full back-walk cycle
        '_faces': {'pa2': 'left'},                        # offering the cup to image-LEFT (hills.py mirrors it by hand)
    },
    'cots': {
        'D1': ['da1', 'da2', 'da3'],                      # props: empty cot, cot with a sleeping soldier, stool with basin
    },
    'child': {
        'A2': ['tb2', 'tb1', 'fa1', 'fa2', 'fa3'],         # back, 3/4 back, back walk reaching up for her mother's hand
        'A1': ['ta1', 'ta2', 'ta3', None, None],           # Nov 28 Flow: front, 3/4 front, profile
        'E1': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],         # Nov 28 Flow: profile walk
    },
    'garcia1874': {
        'P1': ['tb2', 'tb1', 'ta3', None],                 # 1874: dark hair and beard, no scar; back, 3/4 back, profile
    },
    # Philippines, 1901 (Flow, Nov 28): the ph_town set (Ep 2 ch 11, reused in Ep 3)
    'ph_man': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['wa1', 'wa2', None, 'wa3', 'wa4'],          # frames 1,2,4,5 a consistent 3/4 walk; 3 is profile
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        'P1': ['pa1', 'pa2', 'pa3'],                      # hoeing, rice sack on shoulder, squatting rest
    },
    'ph_woman': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': [None, None, 'ea1', 'ea2', 'ea3'],          # frames 1-2 turned toward us; 3-5 true profile
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
        'P1': ['pa1', 'pa2', 'pa3'],                      # winnowing, holding a child's hand (3/4 back), hand at chest
    },
    'ph_child': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],         # a consistent 3/4 run
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
    },
    # Park Row street cast (Flow, Nov 28): walk kits for the crowd. nyc_gent / nyc_clerk: A1 is a green sheet made from
    # the Ep 1 c_gentleman / c_clerk turnaround cells, so the stands match Ep 1 exactly; E1/F1 drawn in Flow from them.
    'nyc_gent': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2', 'tb3'],
        'E1': [None, 'ea1', 'ea2', 'ea3', 'ea4'],          # frame 1 turned 3/4 toward us
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
    },
    'nyc_clerk': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2', 'tb3'],
        'E1': ['ea1', 'ea2', 'ea3', 'ea4', 'ea5'],
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
    },
    'teamster': {                                         # New York working man in winter (replaces the painted placeholder)
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],         # angles wander between 3/4 and profile: used as the 3/4 walk
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
    },
    'nyc_woman': {                                        # New York woman, winter walking dress (replaces the Ep 1 missionary on Park Row)
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': [None, 'ea1', 'ea2', 'ea3', 'ea4'],          # frame 1 turned 3/4
        'F1': ['fa1', 'fa2', 'fa3', 'fa4', 'fa5'],
    },
    # the fever ward's medical staff (Flow, Nov 28): an army surgeon and a contract nurse
    'surgeon': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],          # walk with the bag, a consistent 3/4 heading right
        'P1': ['pa1', 'pa2', 'pa3'],                       # kneeling with the stethoscope, clipboard, taking a pulse (3/4 back)
    },
    'nurse': {
        'A1': ['ta1', 'ta2', 'ta3', 'tb1', 'tb2'],
        'E1': ['wa1', 'wa2', 'wa3', 'wa4', 'wa5'],          # walk with cup and towel, 3/4 heading right
        'P1': ['pa1', 'pa2', 'pa3'],                       # kneeling with a cup, wringing a cloth at a basin stand, cloth to a forehead
    },
}
