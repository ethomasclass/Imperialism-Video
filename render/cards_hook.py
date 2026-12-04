# The redo pass for the old Ep 1 scenes: the decided look is the soft-lit 3D sets with FLAT 2D cut-out people standing
# in them as cards (tests/lookdev/LOOK_BIBLE.md section 8, CARD_CAMERA_RULES.md). This hook runs BEFORE a scene script
# and changes nothing in it: when the scene first calls bpy.ops.render.render, every person the people kit built
# (tests/blender_church/people_samples.py person(), which tags its root) is swapped for a card that faces the camera,
# walks or stands as the 3D figure did, and casts the figure's outline as its shadow.
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep1/blender/<scene>.py -- <out> <scene args>
# Environment:
#   CARDS=1          swap people for cards (a costume with a cut sprite set uses it; the rest get a flat placeholder
#                    silhouette in the costume's colours, to be replaced when its Flow sprites are drawn)
#   QA_OUT=<dir>     build the scene, swap the cards, run the set QA (tests/lookdev/qa_set.py) and quit without rendering
#   MAX_RENDERS=n    stop after n render calls (a cheap preview); SCALE_PCT=p overrides the resolution percentage
import bpy, math, os, re, sys
from mathutils import Vector

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_LOOKDEV = os.path.join(_ROOT, 'tests', 'lookdev')
NO_CARD = {'kamehameha', 'statue'}               # bronze statues built with the people kit stay solid 3D
# costume -> cut sprite set in tests/lookdev/assets/sprites (Flow v3 sheets cut by tests/lookdev/cut_sets.py)
SPRITE_SETS = {
    'queen': 'queen3',
    'businessman': 'c_businessman', 'captain': 'c_admiral', 'minister': 'c_preacher', 'lecturer': 'c_scientist',
    'guard': 'c_guard', 'patrol': 'c_guard',
    'marine': 'c_marine', 'seaman': 'c_seaman', 'sailor': 'c_seaman', 'colour': 'c_seaman',
    'lieutenant': 'c_lieutenant', 'officer': 'c_lieutenant',
    'dock0': 'c_dock', 'dock3': 'c_dock', 'dock4': 'c_dock', 'dock5': 'c_dock', 'dock1': 'c_dock2', 'dock2': 'c_dock2',
    'clerk': 'c_clerk', 'gentleman': 'c_gentleman', 'worker': 'c_townsman',
    'holoku': 'c_holoku', 'missionary': 'c_missionary', 'white_dress': 'c_white_dress',
    'field_cn': 'c_field_cn', 'field_cn2': 'c_field_cn', 'pine_cn': 'c_field_cn',
    'field_jp': 'c_field_jp', 'field_jp2': 'c_field_jp', 'pine_jp': 'c_field_jp', 'pine_jp2': 'c_field_jp',
    'field_pt': 'c_field_pt', 'field_hw': 'c_field_hw', 'pine_hw': 'c_field_hw', 'luna': 'c_luna',
    # Ep 2 (cut by ep2/tools/cut_cards_ep2.py from the Flow sheets of Nov 27)
    'garcia': 'c_garcia',
    'mambi': 'c_mambi', 'mambi3': 'c_mambi', 'mambi4': 'c_mambi', 'mambi5': 'c_mambi', 'mambi_officer': 'c_mambi',
    'mambi2': 'c_mambi2',                                 # santiago.py's COLOUR: the flag bearer
    'us_infantry98': 'c_us_inf', 'sentry': 'c_us_inf',
    'spanish98': 'c_spanish', 'spanish': 'c_spanish',
    'roosevelt': 'c_roosevelt', 'rider': 'c_rider', 'buffalo': 'c_buffalo',
    'farm_w': 'c_farm_w', 'farm_m': 'c_farm_m',
    'newsboy': 'c_newsboy', 'newsboy_call': 'c_newsboy_call', 'pressman': 'c_pressman', 'pressman_sheet': 'c_pressman_sheet',
    'proctor': 'c_proctor', 'port_off': 'c_port_off',
    # Ep 2 extras: Martí seen from behind at his desk (stands in pa2, the back view), the fever-ward orderly, the farm
    # woman's child, García in 1874 (dark hair, no scar). The cots are props in c_cots (da1-3), not a costume.
    'marti': 'c_marti', 'marti_back': 'c_marti', 'orderly': 'c_orderly', 'child': 'c_child', 'farm_child': 'c_child',
    'garcia1874': 'c_garcia1874',
    # Ep 2 #16 / Ep 3: Filipino villagers for ep2/blender/ph_town.py (man pa1 hoeing, pa2 rice sack, pa3 squatting; woman
    # ea profile walk with basket, pa1 kneeling winnowing, pa2 with a small child by the hand, pa3 hand at chest; boy wa = run)
    'ph_man': 'c_ph_man', 'ph_woman': 'c_ph_woman', 'ph_child': 'c_ph_child',
    # Park Row street cast (Nov 28): walk kits; parkrow.py switches its crowd costumes to these
    'nyc_gent': 'c_nyc_gent', 'nyc_clerk': 'c_nyc_clerk', 'nyc_woman': 'c_nyc_woman', 'teamster': 'c_teamster', 'teamster_b': 'c_teamster',
    # fever ward staff (Nov 28)
    'surgeon': 'c_surgeon', 'nurse': 'c_nurse',
    # Ep 3 (cut by ep3/tools/cut_cards_ep3.py from the Flow sheets of Nov 29; check with ep3/tools/sprite_tester.py):
    # the Company C private at breakfast, 1901 (unarmed; poses pa seated, pb look-up, pc standing, pd hauling a rope),
    # and the 2018 Philippine officer (pa/pb bell rope 3/4 back / profile, pc attention, applauding, hands behind back)
    'us_c9': 'c_us_c9', 'officer18': 'c_officer18',
    # 2018 bell-return crowd: a man (cap, polo, jeans; pa filming with a phone, pb seated / applauding / reaching out)
    # and a woman (blouse, navy skirt; pa filming, pb applauding, pc hand on chest / seated on a plastic chair / reaching)
    'ph18_man': 'c_ph18_man', 'ph18_woman': 'c_ph18_woman',
    # the rock pigeon (a creature set: set.json 'creature', no walk kit or turn table; ps perched, fs / fb flap cycles,
    # to take-off; metres per pixel per group in set.json). Scenes place it themselves (ep3/blender/balangiga.py
    # pigeon_card); it is never a 'figure' root, so the person swap above never touches it
    'pigeon': 'c_pigeon',
    # Kawit, June 12, 1898 (sheets Nov 30; ep3/blender/kawit.py): Bautista (pa reading, pb1-3 the flag raise, pc flag held),
    # Aguinaldo (pa hands on the sill, applauding, from behind), the band (one set per player: ta1 / pa1 the playing loop,
    # ta2 3/4 front, tb1 3/4 back drawn LEFT, tb2 back) and the townspeople in their best (pa cheering / waving, pb applauding)
    'bautista98': 'c_bautista98', 'aguinaldo98': 'c_aguinaldo98',
    'band98_cornet': 'c_band98_cornet', 'band98_tuba': 'c_band98_tuba', 'band98_clarinet': 'c_band98_clarinet', 'band98_drum': 'c_band98_drum',
    'ph98_man': 'c_ph98_man', 'ph98_woman': 'c_ph98_woman',
    # Ep 3 scene-agent sets (Dec 1; cut by ep3/tools/cut_cards_ep3.py, facing v3 with stands filed at their REAL drawn
    # bearings, head-scale fixed; see ep3/tools/SPRITES_EP3_STATUS.md for each set's cells, bearings, walks and gaps)
    # ch 3: the Filipino revolutionary soldier; the Kawit v2 redo (merged with the v1 cells where v2 lacks a view)
    'phsol98': 'c_phsol98', 'bautista98v2': 'c_bautista98v2', 'aguinaldo98v2': 'c_aguinaldo98v2',
    'ph98_manv2': 'c_ph98_manv2', 'ph98_womanv2': 'c_ph98_womanv2',
    # ch 4-5: the Olympia's stoker (pa shovel cycle near profile, pb from behind); the coaling porter (always carries a
    # basket: set.json stand_h is his body height; pa passing a basket up overhead)
    'stoker98': 'c_stoker98', 'porter98_m': 'c_porter98_m',
    # (Dec 2, round 2/3 top-ups) the woman porter (T1/T3, walks, basket overhead) and the plain sailor tipping coal
    'porter98_w': 'c_porter98_w', 'seaman98': 'c_seaman98',
    # ch 6-7: Pvt. Grayson, 1st Nebraska (pa rifle at rest, pb calling out, pc aiming) and the Filipino soldier at Santa Mesa;
    # the Faneuil Hall audience seated from behind (the Ep 2 Park Row sets plus ps seated cells)
    'grayson99': 'c_grayson99', 'ph99_sol': 'c_ph99_sol', 'nyc_gent_sit': 'c_nyc_gent_sit', 'nyc_woman_sit': 'c_nyc_woman_sit',
    # ch 8: the 1899 US volunteer; a villager fleeing with a carrying pole (walk-away only)
    'us_vol99': 'c_us_vol99', 'ph_flee': 'c_ph_flee_man', 'ph_flee_man': 'c_ph_flee_man',
    # (Dec 2, round 4) a mother with a bundle on her head leading her boy away (one card: walk-away fa only, never
    # mirrored); the seated Faneuil Hall man in a straw boater and summer suit (seated cells ps1-3 only, as c_fh_gent_*)
    'ph_flee_pair': 'c_ph_flee_pair', 'nyc_boater_sit': 'c_nyc_boater_sit',
    # ch 9: Peking relief 1900: the US Marine (pa kneeling, pb pointing); the relief column, T2 only (Sikh also marching)
    'marine00': 'c_marine00', 'sikh00': 'c_sikh00', 'brit00': 'c_brit00', 'jap00': 'c_jap00', 'rus00': 'c_rus00',
    # ch 10-11: Balangiga / Basey 1901: the townsman (pa sweeping, pb seated on the ground, pc run; no stands), the Basey
    # refugees (man with a pass; woman with a sick child / a bundle on her head; the girl). us_c9 above gained pe guard,
    # pf rope pull overhead (pf*n = rope erased, fists in set.json), pg sentry checking a pass
    'bal_man': 'c_bal_man', 'ba_man': 'c_ba_man', 'ba_woman': 'c_ba_woman', 'ba_child': 'c_ba_child',
    # ch 12: Pennsylvania 1777, the Liberty Bell: the haulers (pa rope pull; pa*n = the drawn rope erased above the fists,
    # fists in set.json), the elder kneeling with a lantern (no stands), the wagon driver (T2 only)
    'pa77_farmer': 'c_pa77_farmer', 'pa77_hand': 'c_pa77_hand', 'pa77_elder': 'c_pa77_elder', 'pa77_driver': 'c_pa77_driver',
    # facing v3 test set (Dec 1): the pose-guide mannequin at the 9 stand bearings and 5 walk bearings
    # (ep3/tools/v3test_set.py); used by ep3/tools/v3test_scene.py and sprite_tester.py, never by a scene
    'v3test': 'c_v3test',
}
# the pitchers are characters: outside their own scenes a 'businessman' in a crowd is an ordinary gentleman
_SCENE = next((os.path.basename(a) for a in sys.argv if a.endswith('.py') and 'cards_hook' not in a and 'utf8' not in a), '')
if _SCENE not in ('pitchroom.py', 'lecture.py', 'docks.py'):
    SPRITE_SETS['businessman'] = 'c_gentleman'
K_KIT = 1.7 / 5.55                                # the people kit's root scale (raw units -> metres)
HOLD = 5                                          # scene frames per walk drawing (the motion tests' timing)
WIN, HOLDW = 6, 4                                 # walk test window, and frames a walk lingers after the feet stop
_state = dict(done=False, renders=0, cards=[])
_real_ops = bpy.ops


def _hexrgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _placeholder(name, cols, skirt, step):
    """a flat paper-doll silhouette in the costume's colours: head, hair, coat, legs or skirt, a dark outline.
       step 0 stands, 1 and 2 are the two walk drawings, 4 stands seen from behind, 3 sits (seen from the front: head, body, lap, shins)"""
    W, H = 96, 256
    img = bpy.data.images.get(name)
    if img:
        return img
    px = [0.0] * (W * H * 4)
    fill = {}

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            fill[(x, y)] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(int(y0 * H), int(y1 * H)):
            for x in range(int(x0 * W), int(x1 * W)):
                put(x, y, c)

    def trap(y0, y1, w0, w1, c, cx=0.5):
        for y in range(int(y0 * H), int(y1 * H)):
            u = (y / H - y0) / max(1e-6, y1 - y0)
            hw = (w0 + (w1 - w0) * u) / 2
            for x in range(int((cx - hw) * W), int((cx + hw) * W)):
                put(x, y, c)

    def disc(cx, cy, r, c, top_only=False):
        for y in range(int((cy - r) * H) - 1, int((cy + r) * H) + 2):
            for x in range(int((cx - r * H / W) * W) - 1, int((cx + r * H / W) * W) + 2):
                if ((x / H - cx * W / H) ** 2 + (y / H - cy) ** 2) <= r * r and (not top_only or y / H > cy - r * 0.1):
                    put(x, y, c)
    coat, skin, hair, legs, shoes = (_hexrgb(cols[k]) for k in ('coat', 'skin', 'hair', 'legs', 'shoes'))
    sw = (0.0, 0.05, -0.05, 0.0, 0.0)[step]            # stride: how far the feet are apart in this drawing
    if step == 3:                                 # seated: everything above the lap as standing, drawn into a shorter box
        H2 = H
        trap(0.0, 0.30, 0.42, 0.42, legs if not skirt else coat)       # shins
        rect(0.36, 0.0, 0.64, 0.03, shoes)
        trap(0.28, 0.42, 0.62, 0.58, coat)                             # lap, toward us
        trap(0.42, 0.72, 0.44, 0.50, coat)
        for side in (-1, 1):
            ax = 0.5 + side * 0.27
            rect(ax - 0.06, 0.40, ax + 0.06, 0.70, coat)
            disc(ax - side * 0.05, 0.40, 0.025, skin)
        rect(0.45, 0.71, 0.55, 0.76, skin)
        disc(0.5, 0.83, 0.075, skin)
        disc(0.5, 0.855, 0.073, hair, top_only=True)
    elif skirt:
        trap(0.0, 0.56, 0.78 + abs(sw), 0.34, coat)
        rect(0.40 - sw, 0.0, 0.47 - sw, 0.025, shoes)
    else:
        for side, s in ((-1, sw), (1, -sw)):
            cx = 0.5 + side * 0.09 + s
            rect(cx - 0.075, 0.03, cx + 0.075, 0.48, legs)
            rect(cx - 0.085, 0.0, cx + 0.095, 0.035, shoes)
        trap(0.36, 0.56, 0.46, 0.40, coat)
    if step != 3:
        trap(0.55, 0.79, 0.40, 0.48, coat)                               # torso
        for side in (-1, 1):                                             # arms
            ax = 0.5 + side * 0.27
            rect(ax - 0.055, 0.44 + abs(sw) * 0.3, ax + 0.055, 0.78, coat)
            disc(ax, 0.43 + abs(sw) * 0.3, 0.022, skin)
        rect(0.45, 0.78, 0.55, 0.83, skin)                               # neck
        disc(0.5, 0.885, 0.06, skin)                                     # head
        disc(0.5, 0.905, 0.058, hair, top_only=True)
        if step == 4:                                                    # from behind: all hair, no face
            disc(0.5, 0.89, 0.063, hair)
    # outline: dark ring two pixels wide around the filled shape
    ink = (0.08, 0.07, 0.07)
    edge = set()
    for (x, y) in fill:
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                if (x + dx, y + dy) not in fill:
                    edge.add((x + dx, y + dy))
    for (x, y) in edge:
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 4
            px[i:i + 4] = [*ink, 1.0]
    for (x, y), c in fill.items():
        i = (y * W + x) * 4
        px[i:i + 4] = [*c, 1.0]
    img = bpy.data.images.new(name, W, H, alpha=True)
    img.alpha_mode = 'STRAIGHT'
    img.pixels = px
    img.update()
    return img


def _sprite_set(costume):
    import json
    nm = SPRITE_SETS.get(costume)
    if not nm:
        return None
    d = os.path.join(_LOOKDEV, 'assets', 'sprites', nm)
    if not os.path.exists(os.path.join(d, 'set.json')):
        return None
    cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    return dict(dir=d, cells=cells, set=st)


def _card_material(name, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.name = 'sprite'
    t.image = img
    t.interpolation = 'Closest' if img.size[0] < 200 else 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.45                       # a flat card never goes black in the shade
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(b.outputs['BSDF'], add.inputs[0])
    nt.links.new(em.outputs['Emission'], add.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(add.outputs['Shader'], mix.inputs[2])
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    if bpy.app.version >= (4, 2, 0):                                 # EEVEE Next
        m.surface_render_method = 'DITHERED'
    else:                                                            # Blender 4.1 (EEVEE legacy): hashed alpha, hashed shadow
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
    m.use_backface_culling = False
    return m


def _descendants(ob):
    out = []
    for c in ob.children:
        out.append(c)
        out.extend(_descendants(c))
    return out


def _convert():
    """swap every tagged person for a card (once, when the scene first renders)"""
    sc = bpy.context.scene
    for root in [o for o in bpy.data.objects if 'figure' in o.keys() and o['figure'] not in NO_CARD]:
        costume = root['figure']
        meshes = [d for d in _descendants(root) if d.type == 'MESH']
        vis0 = any(not d.hide_render for d in meshes) and not root.hide_render
        for d in _descendants(root):
            if not d.get('keep_with_card'):                  # a prop the sprite doesn't draw (the colours) stays 3D
                d.hide_render = True
        arm = next((d for d in root.children if d.type == 'ARMATURE'), None)
        ss = _sprite_set(costume)
        cols = {k: root.get('c_' + k, '#808080') for k in ('coat', 'skin', 'hair', 'legs', 'shoes')}
        imgs = [_placeholder(f'ph_{costume}_{k}', cols, bool(root.get('skirt')), k) for k in range(5)]
        first = imgs[0]
        me = bpy.data.meshes.new('card_' + root.name)
        me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='uv')
        for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = co
        card = bpy.data.objects.new('card_' + root.name, me)
        sc.collection.objects.link(card)
        card.data.materials.append(_card_material('card_' + root.name, first))
        xf = _xf_frames(ss)
        if xf:                                               # (facing v3 / 'xfade': the cross-fade nodes; v1/v2 cards untouched)
            _xf_material(card.data.materials[0])
        mesh = next((d for d in (arm.children if arm else []) if d.type == 'MESH'), None)
        _state['cards'].append(dict(root=root, arm=arm, mesh=mesh, card=card, ss=ss, imgs=imgs, last=None, xf_n=xf,
                                    vis0=vis0, hide=[d for d in _descendants(root) if d is not card and not d.get('keep_with_card')]))
    print(f"CARDS swapped {len(_state['cards'])} people for cards", flush=True)


def _hide_curve(ob):
    ad = ob.animation_data if ob else None
    act = ad.action if ad else None
    if act is None:
        return None
    try:
        return act.fcurves.find('hide_render')
    except Exception:
        return None


def _facing(root):
    """the way the figure looks, flat on the ground (the kit's figures face their root's local -y)"""
    v = root.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-6 else Vector((0, -1, 0))


def _gesturing(arm, root, height):
    """an arm raised or held out from the body (present, point, preach, salute): either hand high, or well away from
    the body's vertical axis"""
    if not arm:
        return False
    foot = root.matrix_world.translation
    for side in ('Left', 'Right'):
        pb = arm.pose.bones.get(side + 'Hand')
        if pb is None:
            continue
        p = arm.matrix_world @ pb.head
        if p.z - foot.z > 0.80 * height or (p - foot).to_2d().length > 0.34 * height:
            return True
    return False


def _update(frame):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        return
    cpos = cam.matrix_world.translation
    right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for c in _state['cards']:
        root, card = c['root'], c['card']
        visible = not root.hide_render and c['vis0']
        for ob in (root, c['arm'], c['mesh']):                     # the scene may key a person in or out
            fc = _hide_curve(ob)
            if fc is not None:
                visible = fc.evaluate(frame) < 0.5
        for d in c['hide']:
            d.hide_render = True
        foot = root.matrix_world.translation.copy()
        height = 1.7 * root.matrix_world.to_scale().z / K_KIT
        act = c['arm'].animation_data.action if (c['arm'] and c['arm'].animation_data) else None
        walking_act = bool(act and act.name.endswith('_baked'))
        # movement since the previous FRAME (the update runs more than once per frame: on the frame change and again
        # before the render, so comparing with the last call would read a walking figure as standing)
        # Walking is judged over a window of WIN frames, and stays on for HOLDW frames after the last movement. The
        # kit's walk moves the root in steps, so a frame-to-frame test flickered between the walk cell and the
        # face-camera stand cell.
        hist = c.setdefault('hist', {})
        hist[frame] = foot.copy()
        older = [f for f in hist if frame - WIN <= f < frame]
        moved = Vector()
        if older:
            f0 = min(older)
            moved = (foot - hist[f0]) / max(1, frame - f0)
            moved.z = 0
        if walking_act or moved.length > 0.004:
            c['wk_until'] = frame + HOLDW
            if moved.length > 0.004:
                c['wdir'] = moved.normalized()
        walking = frame <= c.get('wk_until', -1) and frame >= c.get('wk_until', -1) - HOLDW - WIN
        if root.get('riding'):                     # (Ep 2: carried - a man standing in a boat - not walking)
            walking = False
        d = c.get('wdir') if (walking and c.get('wdir') is not None) else _facing(root)
        flip = d.dot(right) < 0
        # sitting? the head is well below where a standing figure's would be
        seated = False
        if c['arm'] and 'Head' in c['arm'].pose.bones and not walking:
            top = (c['arm'].matrix_world @ c['arm'].pose.bones['Head'].tail).z - foot.z
            seated = top < 0.8 * height
            seat_h = top * 1.04
        ss = c['ss']
        bob = 0.0
        if ss and seated and 'seated' in ss['set'].get('poses', {}):
            cell = ss['set']['poses']['seated']
            if ss['set'].get('facing', 1) >= 3 and cell in ss['set'].get('pose_bearings', {}):   # (v3: a pose group)
                cell, flip = _pick_v3(c, 'v3pose', ss['set']['pose_bearings'][cell], _facing(root).to_2d(),
                                      (cpos - foot).to_2d().normalized(), ss['set'])
            c['xkey'] = ('pick', cell, flip)
            img = bpy.data.images.load(os.path.join(ss['dir'], cell + '.png'), check_existing=True)
            h = seat_h
        elif ss and not seated:
            st, cells = ss['set'], ss['cells']
            cc = (cpos - foot).to_2d().normalized()
            if walking and st.get('facing', 1) >= 2:
                cell, flip, bob = _walk_v2(c, st, cells, d.to_2d(), cc, frame)
                c['tcell'] = None
            elif walking:
                # pick the walk by the bearing of the movement against the camera: toward us (3/4 front walk), across
                # (side walk), away from us (3/4 back walk). Every walk is drawn heading image-right; flip for left.
                lat, toward = d.to_2d().dot(right.to_2d().normalized()), d.to_2d().dot(cc)
                if abs(lat) > 0.92 and st.get('walk_side'):
                    seq = st['walk_side']
                elif toward < -0.25:
                    seq = st.get('walk_away') or (st.get('walk_side') if abs(lat) > 0.5 else None) \
                        or ([st.get('back', 'tb2')] if st.get('back', 'tb2') in cells else st['walk'])
                    if seq is st.get('walk_away'):
                        flip = False                               # drawn straight away; a mirror swaps the rifle side
                elif toward > 0.7 and st.get('walk_toward'):
                    seq = st['walk_toward']                        # straight at the lens: the square-on front walk
                    flip = False
                else:
                    seq = st['walk']
                cell = seq[(frame // HOLD) % len(seq)]
                c['tcell'] = None
            elif st.get('facing', 1) >= 3:
                cell, flip = _stand_v3(c, st, cells, root, cc, foot, right, height)
            else:
                f = _facing(root).to_2d()
                a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
                err = lambda t: abs((a - t[0] + 180) % 360 - 180)
                turns = [tuple(t) for t in st['turn']]
                best = min(turns, key=err)
                prev = c.get('tcell')                              # hysteresis: no ping-pong at a boundary
                if prev in turns and err(prev) < err(best) + 12:
                    best = prev
                c['tcell'] = best
                cell, flip = best[1], best[2]
                if abs(a) >= 115 and 'tb2' in cells:            # Flow's 3/4-back drawings turn the head to profile, so a
                    cell, flip = 'tb2', False                   # crowd facing away "looked back" at us: use the full back
                if 'gesture' in st.get('poses', {}) and _gesturing(c['arm'], root, height):
                    # the pose is drawn reaching toward image-right; a scene can name what the figure points at
                    tgt = root.get('point_at')
                    side = (Vector(tgt) - foot).dot(right) if tgt is not None else -a
                    cell, flip = root.get('gesture_cell') or st['poses']['gesture'], side < 0
                    if st.get('faces', {}).get(cell) == 'left':  # (a pose Flow drew reaching image-left)
                        flip = not flip
            # (for the cross-fade: a walk stepping through one kit is not a change of drawing; anything else is)
            c['xkey'] = ('walk', c.get('wkit'), flip) if (walking and c.get('wkit') is not None) else ('pick', cell, flip)
            img = bpy.data.images.load(os.path.join(ss['dir'], cell + '.png'), check_existing=True)
            info = cells[cell]
            # ('stand_h', Dec 1: a set with no plain standing cell, the porter who always carries a basket over his
            # head, gives the standing body's px height itself)
            h = height * 0.93 * info['h'] / st.get('stand_h', cells[st['stand']]['h'])
        elif seated:
            img = c['imgs'][3]
            h = seat_h
        else:
            back = _facing(root).to_2d().dot((cpos - foot).to_2d()) < 0 and not walking
            img = c['imgs'][(1 + (frame // HOLD) % 2) if walking else (4 if back else 0)]
            h = height
        card.data.materials[0].node_tree.nodes['sprite'].image = img
        w = h * img.size[0] / img.size[1]
        for v, (x, z) in zip(card.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
            v.co = (x, 0, z)
        card.location = foot
        if bob:
            card.location.z += bob * h
        to_cam = cpos - foot
        card.rotation_euler = (0, 0, math.atan2(to_cam.y, to_cam.x) + math.pi / 2)
        card.scale = (-1 if flip else 1, 1, 1)
        card.hide_render = not visible
        _beam(c, root, card, foot, cpos, w, h, frame, visible)


# Facing v2 (Ep 2 facing audit, Nov 28; ep2/blender/NOTES_facings.md). Used for sets whose set.json has 'facing': 2
# (ep2/tools/cut_cards_ep2.py writes it); Ep 1 sets keep the walk choice above unchanged.
# The walk's bearing b is measured in the CARD's own frame (the card turns to the camera's position, so its image-right
# is perpendicular to the line to the lens, not the camera's right vector, which differs off-axis by up to half the
# field of view): b = 0 walking straight at the lens, 90 across it, 180 straight away. Each walk kit stands for one
# bearing: walk_toward 0 (g), walk 45 (w, three-quarter front), walk_side 90 (e, profile), walk_away34 135 (h,
# three-quarter back), walk_away 180 (f). The nearest kit within WALK_TOL degrees is used; a kit drawn heading
# image-right is mirrored when the walker moves image-left (with a dead band, so a man walking straight down the lens
# doesn't flip back and forth as he crosses the frame's centre). With no kit near enough the walker shows the turn
# table's drawing for the way he is going (the stand logic, facing = direction of travel) with a small step bob,
# instead of a cycle drawn at the wrong angle (a back walk sliding sideways, a 3/4 front walk going away).
WALK_TOL = 50.0
STEP_BOB = 0.012                                  # static-cell walkers rise this fraction of their height on alternate drawings


def _turn_pick(c, st, cells, f, cc, key):
    """the turn table's (cell, flip) for a figure facing f (2D), with hysteresis under c[key]"""
    a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
    err = lambda t: abs((a - t[0] + 180) % 360 - 180)
    turns = [tuple(t) for t in st['turn']]
    if not turns:
        return st['stand'], False
    best = min(turns, key=err)
    prev = c.get(key)
    if prev in turns and err(prev) < err(best) + 12:
        best = prev
    c[key] = best
    cell, flip = best[1], best[2]
    if abs(a) >= 115 and 'tb2' in cells:          # (Flow's 3/4 backs turn the head to profile: the full back reads better)
        cell, flip = 'tb2', False
    return cell, flip


def _walk_v2(c, st, cells, d, cc, frame):
    xa = Vector((-cc.y, cc.x))                    # the card's image-right, on the ground
    lat, toward = d.dot(xa), d.dot(cc)
    b = math.degrees(math.atan2(abs(lat), toward))
    if abs(lat) > 0.12 or 'wflip' not in c:
        c['wflip'] = lat < 0
    ok = lambda q: bool(q) and len(q) >= 2 and all(x in cells for x in q)
    kits = []
    if ok(st.get('walk_toward')):
        kits.append((0.0, st['walk_toward'], False))
    if ok(st.get('walk')) and st.get('walk') != st.get('walk_side'):
        kits.append((45.0, st['walk'], True))
    if ok(st.get('walk_side')):
        kits.append((90.0, st['walk_side'], True))
    if ok(st.get('walk_away34')):
        kits.append((135.0, st['walk_away34'], True))
    if ok(st.get('walk_away')):
        kits.append((180.0, st['walk_away'], False))
    if kits:
        best = min(kits, key=lambda k: (abs(b - k[0]), -abs(k[0] - 90)))   # (a tie goes to the depth-wise kit)
        prev = next((k for k in kits if k[0] == c.get('wkit')), None)
        if prev is not None and abs(b - prev[0]) < abs(b - best[0]) + 10:
            best = prev
        if abs(b - best[0]) <= WALK_TOL:
            c['wkit'] = best[0]
            seq = best[1]
            return seq[(frame // HOLD) % len(seq)], (c['wflip'] if best[2] else False), 0.0
    c['wkit'] = None
    if st.get('facing', 1) >= 3:                  # (v3: the nearest of the 16 stand directions)
        cell, flip = _pick_v3(c, 'wtcell', st.get('turn', []), d, cc, st)
    else:
        cell, flip = _turn_pick(c, st, cells, d, cc, 'wtcell')
    return cell, flip, STEP_BOB * ((frame // HOLD + int(c['root'].get('walk_phase', 0) or 0)) % 2)


# Facing v3 (Dec 1, 2026; ep3/scenes/FACINGS_V3.md in the style repo, log in ep3/tools/NOTES_sprites.md "Facing v3").
# Used for sets whose set.json has 'facing': 3 (ep3/tools/cut_cards_ep3.py writes it from T1-T3 sheets). v1/v2 sets
# never reach this code, except the opt-in cross-fade ('xfade': true in a v2 set.json).
# Stand cells are named by the bearing they were drawn at (0 faces the lens, 90 profile facing image-right, 180 back):
#   s000 s022 s045 s067 s090 s112 s135 s157 s180     (T1 = s000 s022 s045, T2 = s067 s090 s112, T3 = s135 s157 s180)
# set.json 'bearings' lists the drawn ones, 'stand_cells' {bearing: cell}, and 'turn' is the signed table the picker
# uses (the cutter writes it): [a, cell, flip] with a = -b (unmirrored, the drawing faces image-right) and +b
# (mirrored) for 0 < b < 180, so 9 drawings give 16 directions; a cell recorded as drawn 'left' in 'faces' swaps them.
# Walks are unchanged (_walk_v2 over the 5 walk kits g/w/e/h/f). Poses: 'pose_bearings' {group: [[a, cell, flip], ..]}
# (the cutter builds it from the spec's '_bearings'); a root with a 'pose' property naming a group (pa, pb ...), and
# a set whose poses.seated / poses.gesture names a group, get the nearest drawn bearing of that pose.
# Hysteresis: the picker keeps the previous drawing until another is V3_HYST degrees nearer (+-3 deg about the
# 11.25-deg boundary), so a figure standing on a boundary does not flicker.
# Cross-fade: when the drawing on a card changes (a new bearing, a new walk kit, a mirror flip, stand <-> walk), the
# old drawing fades out under the new one over XF_FRAMES frames instead of popping. Stepping through one walk cycle
# never fades. Done in the card material: a second image node 'sprite_prev' (sampled through a Mapping node so the old
# drawing keeps its own size and mirror on the new quad) mixed with 'sprite' by the value node 'xf_fac', set per frame.
V3_HYST = 6.0
XF_FRAMES = 3                                     # blended frames (weights 1/4, 2/4, 3/4 of the new drawing at 24 fps)


def _pick_v3(c, key, table, f, cc, st):
    """nearest [a, cell, flip] of a signed bearing table for a figure facing f (2D), hysteresis under c[key]"""
    a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
    tab = [tuple(t) for t in table]
    if not tab:
        return st['stand'], False
    err = lambda t: abs((a - t[0] + 180) % 360 - 180)
    best = min(tab, key=err)
    prev = c.get(key)
    if prev in tab and err(prev) < err(best) + float(st.get('hyst', V3_HYST)):
        best = prev
    c[key] = best
    return best[1], best[2]


def _stand_v3(c, st, cells, root, cc, foot, right, height):
    f = _facing(root).to_2d()
    pb = st.get('pose_bearings', {})
    pose = root.get('pose')
    if pose in pb:                                # a scene asked for a pose group: its nearest drawn bearing
        return _pick_v3(c, 'v3pose', pb[pose], f, cc, st)
    g = st.get('poses', {}).get('gesture')
    if g and _gesturing(c['arm'], root, height):
        if g in pb:
            return _pick_v3(c, 'v3pose', pb[g], f, cc, st)
        tgt = root.get('point_at')                # (a single drawn gesture: as v2, mirrored toward the target)
        a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
        side = (Vector(tgt) - foot).dot(right) if tgt is not None else -a
        cell = root.get('gesture_cell') or g
        flip = side < 0
        return cell, (not flip) if st.get('faces', {}).get(cell) == 'left' else flip
    return _pick_v3(c, 'v3cell', st.get('turn', []), f, cc, st)


def _xf_frames(ss):
    """frames of cross-fade for this set: on by default for facing v3, opt-in ('xfade': true) for v2; 0 = off"""
    if not ss:
        return 0
    st = ss['set']
    on = st.get('xfade')
    if on is None:
        on = st.get('facing', 1) >= 3
    if not on or st.get('facing', 1) < 2:
        return 0
    return int(st.get('xfade_frames', XF_FRAMES))


def _xf_material(m):
    """add the cross-fade to a card material made by _card_material: colour = the alpha-weighted mix of 'sprite_prev'
    and 'sprite', alpha = mix of both alphas, by 'xf_fac' (1 = only the new drawing, the idle state)"""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    t = N['sprite']
    b = N['Principled BSDF']
    em = next(n for n in N if n.type == 'EMISSION')
    mix = next(n for n in N if n.type == 'MIX_SHADER')
    uv = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.name = 'xf_map'
    mp.vector_type = 'POINT'
    L.new(uv.outputs['UV'], mp.inputs['Vector'])
    tp = N.new('ShaderNodeTexImage')
    tp.name = 'sprite_prev'
    tp.image = t.image
    tp.interpolation = t.interpolation
    tp.extension = 'CLIP'                         # outside the old drawing's own rectangle: transparent
    L.new(mp.outputs['Vector'], tp.inputs['Vector'])
    fac = N.new('ShaderNodeValue')
    fac.name = 'xf_fac'
    fac.outputs[0].default_value = 1.0

    def op(kind, a, b_):
        n = N.new('ShaderNodeMath')
        n.operation = kind
        for i, v in enumerate((a, b_)):
            if isinstance(v, float):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    inv = op('SUBTRACT', 1.0, fac.outputs[0])
    w_old = op('MULTIPLY', tp.outputs['Alpha'], inv)
    w_new = op('MULTIPLY', t.outputs['Alpha'], fac.outputs[0])
    alpha = op('ADD', w_old, w_new)
    share = op('DIVIDE', w_new, op('MAXIMUM', alpha, 1e-4))
    col = N.new('ShaderNodeMixRGB')
    col.name = 'xf_col'
    L.new(share, col.inputs['Fac'])
    L.new(tp.outputs['Color'], col.inputs['Color1'])
    L.new(t.outputs['Color'], col.inputs['Color2'])
    L.new(col.outputs['Color'], b.inputs['Base Color'])
    L.new(col.outputs['Color'], em.inputs['Color'])
    L.new(alpha, mix.inputs['Fac'])


def _xf_state(card):
    nd = card.data.materials[0].node_tree.nodes
    img = nd['sprite'].image
    vs = card.data.vertices
    return dict(img=img.name if img else '', flip=card.scale[0] < 0, w=abs(vs[1].co.x - vs[0].co.x) or 1e-6,
                h=abs(vs[2].co.z - vs[1].co.z) or 1e-6)


_CYC_WALK = {'ga', 'wa', 'ea', 'ha', 'fa'}


def _cyc_group(img_name):
    """the cycle group of a cell image ('pa1.png' -> 'pa', 'ea4.png.001' -> 'ea'): pose cells (p*) and walk cells step
    within their group without a cross-fade; stand and turn cells (s000, ta1, tb2) return None (a change there fades)"""
    m = re.match(r'([a-z]+)\d', os.path.basename(img_name or ''))
    if not m:
        return None
    g = m.group(1)
    return g if (g.startswith('p') or g in _CYC_WALK) else None


def _xfade(frame):
    """after the hook and any scene wrappers (card_poses, card_extras) have set this frame's drawing: start or carry on
    a cross-fade on every card that has one. Idempotent within a frame (the update runs more than once per frame)."""
    for c in _state['cards']:
        n = c.get('xf_n')
        if not n:
            continue
        card = c['card']
        nd = card.data.materials[0].node_tree.nodes
        cur = _xf_state(card)
        xf = c.get('xf')
        key = c.get('xkey')
        if xf is None or not (0 <= frame - xf['frame'] <= 2):     # first frame, or a jump: no fade
            xf = c['xf'] = dict(frame=frame, cur=cur, key=key, prev=None, start=-10 ** 9)
        elif frame != xf['frame'] or (cur['img'], cur['flip']) != (xf['cur']['img'], xf['cur']['flip']):
            if (cur['img'], cur['flip']) != (xf['cur']['img'], xf['cur']['flip']):
                step = key is not None and key[0] == 'walk' and key == xf['key']
                # (Dec 1: an action/pose cycle a scene wrapper steps through, e.g. the stoker's shovel pa1-pa3, is not a
                # change of drawing either: same pose group and same mirror = hard step, no fade; it double-exposed)
                pc, pp = _cyc_group(cur['img']), _cyc_group(xf['cur']['img'])
                if pc is not None and pc == pp and cur['flip'] == xf['cur']['flip']:
                    step = True
                if not step and frame != xf['frame']:
                    xf['prev'], xf['start'] = xf['cur'], frame
            xf['cur'], xf['key'], xf['frame'] = cur, key, frame
        k = frame - xf['start']
        prev = xf['prev']
        if prev is not None and 0 <= k < n and prev['img'] in bpy.data.images:
            u = (k + 1) / (n + 1)
            nd['sprite_prev'].image = bpy.data.images[prev['img']]
            sx, sy = cur['w'] / prev['w'], cur['h'] / prev['h']
            if prev['flip'] != cur['flip']:
                sx = -sx
            mp = nd['xf_map']
            mp.inputs['Scale'].default_value = (sx, sy, 1.0)
            mp.inputs['Location'].default_value = (0.5 - 0.5 * sx, 0.0, 0.0)
            nd['xf_fac'].outputs[0].default_value = u
        else:
            nd['xf_fac'].outputs[0].default_value = 1.0
            nd['sprite_prev'].image = nd['sprite'].image


def _tick(frame):
    _update(frame)
    _xfade(frame)


_BFX = {}


def _beam(c, root, card, foot, cpos, w, h, frame, visible):
    """a person whose root has beam = [first frame, frames] materialises in a column of light (render/beam_fx.py):
    the card builds up from the floor, cropped at the reveal line, and is hidden before it starts"""
    bm = root.get('beam')
    if bm is None:
        return
    if not _BFX:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beam_fx.py')
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), _BFX)
    if 'bfx' not in c:
        c['bfx'] = _BFX['Beam']('beam_' + root.name, light_w=float(root.get('beam_light', 60.0)))
    u = (frame - float(bm[0])) / max(1.0, float(bm[1]))
    to_cam = (cpos - foot)
    to_cam.z = 0
    toward = to_cam.normalized() * -0.08                    # the column just behind the card
    reveal = c['bfx'].set(foot, card.rotation_euler[2], w, h, u, toward=toward, visible=visible)
    for v, z in zip(card.data.vertices, (0, 0, h * reveal, h * reveal)):
        v.co.z = z
    uv = card.data.uv_layers[0].data
    for i, co in enumerate(((0, 0), (1, 0), (1, reveal), (0, reveal))):
        uv[i].uv = co
    if reveal <= 0.002:
        card.hide_render = True


def _before_render():
    sc = bpy.context.scene
    if not _state['done']:
        _state['done'] = True
        if os.environ.get('CARDS') or os.environ.get('QA_OUT'):
            _convert()
            bpy.app.handlers.frame_change_post.append(lambda s, *a: _tick(s.frame_current))
        if os.environ.get('QA_OUT'):
            _update(sc.frame_current)
            g = {'__name__': 'qa_set'}
            exec(compile(open(os.path.join(_LOOKDEV, 'qa_set.py'), encoding='utf-8').read(), 'qa_set.py', 'exec'), g)
            out = os.environ['QA_OUT']
            os.makedirs(out, exist_ok=True)
            g['qa'](out, ignore=tuple(os.environ.get('QA_IGNORE', 'ground,terrain,sea,water,ocean,sky,haze,card_,contact,floor,road,grass,dust,cloud,smoke,spray,wake,foam').split(',')),
                    assemblies=(), auto_family=True)
            print('QA done; quitting without rendering', flush=True)
            sys.stdout.flush()
            os._exit(0)
    if os.environ.get('SCALE_PCT'):
        sc.render.resolution_percentage = int(os.environ['SCALE_PCT'])
    if _state['cards']:
        _tick(sc.frame_current)
    _state['renders'] += 1
    mx = int(os.environ.get('MAX_RENDERS', '0'))
    if mx and _state['renders'] > mx:
        print(f'MAX_RENDERS {mx} reached; quitting', flush=True)
        sys.stdout.flush()
        os._exit(0)


class _RenderMod:
    def __getattr__(self, k):
        fn = getattr(_real_ops.render, k)
        if k != 'render':
            return fn

        def render(*a, **kw):
            _before_render()
            return fn(*a, **kw)
        return render


class _Ops:
    render = _RenderMod()

    def __getattr__(self, k):
        return getattr(_real_ops, k)


bpy.ops = _Ops()
print('CARDS hook installed:', {k: os.environ.get(k) for k in ('CARDS', 'QA_OUT', 'MAX_RENDERS', 'SCALE_PCT')}, flush=True)
