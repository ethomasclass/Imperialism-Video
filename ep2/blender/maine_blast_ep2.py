# Ep 2, end of ch 5 into the head of ch 6: the night of February 15, 1898 in Havana harbor, in full motion. Replaces Ep 1's
# 3.5 s maine_blast.mp4 (two stills cut together). The Ep 1 harbor (ep1/blender/havana.py) and ship (maine_ship.py) are
# reused as they are: havana.py is executed up to its finishing pass, then this script adds the motion and the event.
#
#   blender -b --python render/utf8.py --python ep2/blender/maine_blast_ep2.py -- <out_dir> [scale%] [shot]
#   (Blender 4.1, EEVEE legacy.) No people in this sequence, so no CARDS: the rescuers are distant boat silhouettes.
#   shot: calm | blast | burn | sink   (default calm). Frames go to <out_dir>/<shot>/0000.png ... (resumable)
#   environment:
#     FRAMES=a,b,c   only these shot-local frames; STEP=n every n-th frame; FORCE=1 re-render frames already on disk
#     STILLS=1       write the chosen frames as <out_dir>/_stills/<shot>_<frame>.png instead (look checks)
#
# One continuous event timeline, global frame g at 24 fps, g = 0 at "Six days after" (ch 5, 77.02 s):
#   calm   g   0..105  (4.42 s)  ch 5 77.02 -> 81.24 (end of chapter) + a 0.18 s handle
#   blast  g 101..249  (6.21 s)  ch 6 0.00 -> 6.21. THE FLASH is global frame 130 = blast-shot frame 29 = ch 6 1.208 s
#   burn   g 250..350  (4.21 s)  ch 6 6.25 -> 10.42
#   sink   g 351..485  (5.63 s)  ch 6 10.46 -> 16.08 ("Nobody knew what" is ch 6 14.70 s = sink frame 102; the rest is handle)
# Effects are keyed on twos (12 fps, held), like the rest of the Ep 2 sets; cameras and the flash light run at 24.
#
# The record (Sigsbee, The "Maine", 1899; the 1898 Court of Inquiry; wreck photographs, March 1898):
#   - 9:40 p.m., the forward magazines exploded; the bow was destroyed and the forward superstructure thrown up into a
#     twisted heap; the ship sank within minutes and settled on the harbor bottom (about 11 m) with the wrecked upper
#     works and the masts above water; fires burned on the wreck through the night; boats from the Spanish cruiser
#     Alfonso XII and the Ward liner City of Washington picked up survivors; 266 men died.
#   - Sigsbee calls it "a dark, overcast night": no moon is drawn. The "moonlit" shimmer of the brief is the overcast's
#     glow and the town's lamps on the water (havana.py's night look).
#   - Staged, not documented: the sinking is compressed into ~10 s across three cuts (in life, minutes); the list,
#     the fore mast's lean and the toppled forward funnel are illustrative; the Morro light is drawn as a sweeping
#     beam (it was a flashing light; the sweep is the readable picture of it). No bodies, no figures but tiny dark
#     rowers in distant boats.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.normpath(os.path.join(HERE, '..', '..', 'ep1', 'blender'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/maine_blast')
SCALE = int(argv[1]) if len(argv) > 1 else 50
SHOT = argv[2] if len(argv) > 2 else 'calm'
FPS = 24
FG = 130                                                       # the flash, global frame
SHOTS = {'calm': (0, 105), 'blast': (101, 249), 'burn': (250, 350), 'sink': (351, 485)}
G0, G1 = SHOTS[SHOT]
NG = 490

HEAD = math.radians(135.0)                                     # as havana.py
BOW = Vector((math.cos(HEAD), math.sin(HEAD), 0))
STBD = Vector((math.sin(HEAD), -math.cos(HEAD), 0))
Z = Vector((0, 0, 1))
# cameras: (pos0, look0, lens0) -> (pos1, look1, lens1) over the shot, eased
CAMS = {
    'calm': ((-BOW * 128 + STBD * 77 + Z * 3.0, -BOW * 128 + STBD * 77 + Vector((math.cos(math.radians(152)), math.sin(math.radians(152)), 0)) * 300 + Z * 22.0, 24.0),
             (-BOW * 114 + STBD * 69 + Z * 2.8, -BOW * 114 + STBD * 69 + Vector((math.cos(math.radians(153)), math.sin(math.radians(153)), 0)) * 300 + Z * 22.0, 25.0)),
    'blast': ((STBD * 215 - BOW * 20 + Z * 6.5, BOW * 14 + Z * 30.0, 27.0),
              (STBD * 205 - BOW * 24 + Z * 6.0, BOW * 12 + Z * 33.0, 27.5)),
    'burn': ((BOW * 78 + STBD * 52 + Z * 2.6, BOW * 4 + STBD * -2 + Z * 11.0, 26.0),
             (BOW * 70 + STBD * 44 + Z * 2.4, BOW * 4 + STBD * -2 + Z * 12.0, 27.0)),
    'sink': ((-BOW * 92 - STBD * 62 + Z * 4.5, BOW * 8 + Z * 13.0, 30.0),
             (-BOW * 104 - STBD * 70 + Z * 5.2, BOW * 8 + Z * 13.5, 29.0)),
}

# ================================================================ the Ep 1 harbor, built as it is (night, the ship at her buoy)
os.environ['LOOK'] = 'night'
os.environ['CAM'] = 'shot_' + SHOT
os.environ['N'] = str(NG)
os.environ.pop('FLASH', None)
os.environ.pop('NO_MAINE', None)
src = open(os.path.join(EP1, 'havana.py'), encoding='utf-8').read()
i_fin = src.index('# ================================================================ the finishing pass')
i_end = src.index('sc.render.resolution_percentage = SCALE')
part1, part2 = src[:i_fin], src[i_fin:i_end]
assert part1.count('EYE = set_cam(CAMN)') == 1
part1 = part1.replace('EYE = set_cam(CAMN)', 'CAMS.update(EXTRA_CAMS)\nEYE = set_cam(CAMN)')
H = {'__file__': os.path.join(EP1, 'havana.py'), '__name__': 'havana',
     'EXTRA_CAMS': {'shot_' + k: (v[0][0], v[0][1], v[0][2]) for k, v in CAMS.items()}}
saved_argv = sys.argv
sys.argv = [sys.argv[0], '--', OUT, str(SCALE), 'still']
exec(compile(part1, H['__file__'], 'exec'), H)
sc, M, MW, CG, LAMPS, EYE = H['sc'], H['M'], H['MW'], H['CG'], H['LAMPS'], H['EYE']
box, cyl, ico, mesh_from, empty, lin, mat = (CG[k] for k in ('box', 'cyl', 'ico', 'mesh_from', 'empty', 'lin', 'mat'))
emis, glow = H['emis'], H['glow']
sc.render.fps = FPS
sc.frame_start, sc.frame_end = G0, G1
rnd = random.Random(215)

KF = list(range(G0 - (G0 % 2) - 2, G1 + 3, 2))                 # effect keys on twos (a margin either side)
KF = [f for f in KF if f >= 0]
CF = list(range(G0, G1 + 1))                                   # camera / flash keys every frame


def te_of(f):
    return (f - FG) / FPS


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_in(x):
    x = clamp(x)
    return x * x


def bake(idb, path, frames, vals, interp='CONSTANT'):
    """write keys straight into an action (thousands of keys, fast)"""
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    vals = [tuple(v) if isinstance(v, (tuple, list, Vector, Euler)) else (v,) for v in vals]
    ii = {'CONSTANT': 0, 'LINEAR': 1, 'BEZIER': 2}[interp]
    for i in range(len(vals[0])):
        fc = ad.action.fcurves.find(path, index=i) or ad.action.fcurves.new(path, index=i)
        kp = fc.keyframe_points
        n0 = len(kp)
        kp.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            p = kp[n0 + j]
            p.co = (f, float(v[i]))
            p.interpolation = interp
        fc.update()


def fxmat(name, strength, blend=True):
    """emission coloured by the object's colour; its alpha fades the object (one material, many keyed objects)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Strength'].default_value = strength
    nt.links.new(oi.outputs['Color'], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if blend:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(oi.outputs['Alpha'], mx.inputs['Fac'])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs['Surface'])
        m.blend_method = 'BLEND'
        m.show_transparent_back = True
    else:
        nt.links.new(e.outputs[0], o.inputs['Surface'])
    m.shadow_method = 'NONE'
    m.use_backface_culling = False
    return m


def setmat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def rgba(hexcol, k=1.0, a=1.0):
    c = lin(hexcol)
    return (c[0] * k, c[1] * k, c[2] * k, a)


# ================================================================ the ship's pose over the event
L, ZD, HD = M['L'], M['ZD'], M['HD']
fx = M['fx']
C_LOC = Vector((fx(0.82), 0.0, 6.0))                           # the forward magazines (as havana.py's FLASH)
C = MW @ C_LOC
BREAK = fx(0.66)
SECOND = [(0.62, Vector((fx(0.74), -3.0, 5.0)), 0.75), (1.42, Vector((fx(0.68), 4.0, 7.0)), 0.6), (2.67, Vector((fx(0.6), -2.0, 8.0)), 0.5)]


def ship_pose(te):
    """the after body: (z, roll, pitch). A jolt at the blast, then it settles and lists (te 4.6 -> 13)"""
    if te < 0:
        return 0.0, 0.0, 0.0
    j = math.exp(-te / 0.7)
    jz = 0.7 * j * math.sin(te * 7.0)
    jr = math.radians(2.2) * j * math.sin(te * 4.4 + 0.4)
    s = smooth((te - 4.6) / 8.4)
    return -6.3 * s + jz, math.radians(-7.5) * s ** 1.15 + jr, math.radians(2.0) * s + math.radians(1.2) * smooth(te / 1.2) * (1 - s)


def ship_matrix(te):
    z, r, p = ship_pose(te)
    return Matrix.Translation((0, 0, z)) @ Euler((r, p, HEAD), 'XYZ').to_matrix().to_4x4()


def fwd_local(te):
    """the bow, about the break: heaved up by the blast, then nose down and gone (te 0 -> 4.4)"""
    P = Vector((BREAK, 0.0, -2.0))
    if te < 0:
        return Matrix.Identity(4)
    up = 1.6 * math.sin(math.pi * clamp(te / 0.7)) if te < 0.7 else 0.0
    k = ease_in((te - 0.25) / 4.2)
    pitch = math.radians(-6.0) * math.sin(math.pi * clamp(te / 0.9)) + math.radians(34.0) * k
    roll = math.radians(9.0) * k
    R = Euler((roll, pitch, 0.0), 'XYZ').to_matrix().to_4x4()
    return Matrix.Translation(P + Vector((1.5 * k, 0, up - 15.0 * k))) @ R @ Matrix.Translation(-P)


def world_at(local, te):
    return ship_matrix(te) @ Vector(local)


root, fwd, aft = M['root'], M['fwd'], M['aft']
bake(root, 'location', KF, [(0, 0, ship_pose(te_of(f))[0]) for f in KF])
bake(root, 'rotation_euler', KF, [(ship_pose(te_of(f))[1], ship_pose(te_of(f))[2], HEAD) for f in KF])
fl = [fwd_local(te_of(f)).decompose() for f in KF]
bake(fwd, 'location', KF, [d[0] for d in fl])
bake(fwd, 'rotation_euler', KF, [d[1].to_euler('XYZ') for d in fl])
bpy.context.view_layer.update()


def hide_at(ob, f_hide, f_show=None):
    """hide_render keys: shown, hidden at f_hide (and shown again at f_show)"""
    fr, vs = [0, f_hide], [0, 1]
    if f_show is not None:
        fr, vs = [0, f_show], [1, 0]
    bake(ob, 'hide_render', fr, vs)
    ob.hide_render = False


def centre_x(ob):
    return sum((Vector(c) for c in ob.bound_box), Vector()).x / 8 + (ob.location.x if ob.parent in (fwd, aft) else 0)


# the forward third: the hull drops away, everything on it is blown off at the flash
keep_fwd = {'maine_hull_fwd', 'maine_hull_fwd_deck', 'maine_hull_fwd_boot'}
for ob in list(fwd.children):
    if ob.name not in keep_fwd:
        hide_at(ob, FG)
for ob in fwd.children:
    if ob.name in keep_fwd:
        hide_at(ob, FG + int(5.0 * FPS))
# on the after body: the bridge, conning tower and anything else just aft of the break goes; the masts stay
FORE_MAST = [n for n in bpy.data.objects.keys() if n.startswith('maine_') and n.endswith('_fore') or n.startswith('maine_shroud_fore') or n.startswith('maine_tstay_fore')]
for ob in list(aft.children):
    n = ob.name
    if n in FORE_MAST or n.startswith('maine_hull_aft'):
        continue
    if n in ('maine_forestay', 'maine_triatic') or centre_x(ob) > fx(0.6):
        hide_at(ob, FG)
for n in [n for n in bpy.data.objects.keys() if n.startswith('chain')]:
    hide_at(bpy.data.objects[n], FG)


def pivot(name, loc, members):
    pv = empty(name, loc, parent=aft)
    bpy.context.view_layer.update()
    inv = pv.matrix_world.inverted()
    for ob in members:
        mw = ob.matrix_world.copy()
        ob.parent = pv
        ob.matrix_parent_inverse = inv @ mw @ ob.matrix_basis.inverted()
    return pv


bpy.context.view_layer.update()
xm = fx(0.645)
fm = pivot('fore_pivot', (xm, 0, HD), [bpy.data.objects[n] for n in FORE_MAST])
bake(fm, 'rotation_euler', KF, [(math.radians(-6.0) * smooth(te_of(f) / 1.4), math.radians(16.0) * smooth(te_of(f) / 1.4) + math.radians(3) * smooth((te_of(f) - 6) / 6), 0) for f in KF])
x1 = fx(0.555)
f1 = pivot('funnel1_pivot', (x1, 0, HD + 1.5), [bpy.data.objects[n] for n in ('maine_funnel1', 'maine_fband1', 'maine_fpipe1')])
bake(f1, 'rotation_euler', KF, [(math.radians(14.0) * smooth(te_of(f) / 1.0), math.radians(-28.0) * smooth(te_of(f) / 1.0) + math.radians(-30) * smooth((te_of(f) - 7) / 5), 0) for f in KF])
x0 = fx(0.47)
f0 = pivot('funnel0_pivot', (x0, 0, HD + 1.5), [bpy.data.objects[n] for n in ('maine_funnel0', 'maine_fband0', 'maine_fpipe0')])
bake(f0, 'rotation_euler', KF, [(math.radians(5.0) * smooth(te_of(f) / 1.2), math.radians(-8.0) * smooth(te_of(f) / 1.2), 0) for f in KF])

# the twisted heap where the forward superstructure was thrown up and fell back (hung on the after body, so it sinks)
IRON_B, IRON_R, PLATE_W, PLATE_S = '#2c2826', '#4a3a30', '#cfc6b0', '#8a8272'
rh = random.Random(1898)
heap = []
for k in range(34):
    x = rh.uniform(fx(0.57), fx(0.71))
    y = rh.uniform(-7.5, 7.5) * (1 - 0.5 * clamp((x - fx(0.66)) / 6))
    hz = ZD + 7.5 * math.exp(-((x - fx(0.635)) / 6.5) ** 2) * (1 - abs(y) / 10)
    w, d, t = rh.uniform(2.0, 6.5), rh.uniform(1.4, 4.5), rh.uniform(0.15, 0.4)
    col = rh.choice((IRON_B, IRON_B, IRON_R, PLATE_W, PLATE_S))
    ob = box(f'heap{k}', -w / 2, -d / 2, -t / 2, w / 2, d / 2, t / 2, col, parent=aft)
    ob.location = (x, y, rh.uniform(ZD, hz))
    ob.rotation_euler = (rh.uniform(-1.2, 1.2), rh.uniform(-1.2, 1.2), rh.uniform(0, 3.14))
    heap.append(ob)
for k in range(9):                                             # bent beams and davits sticking up out of it
    a = Vector((rh.uniform(fx(0.59), fx(0.69)), rh.uniform(-6, 6), ZD + rh.uniform(1.0, 4.0)))
    b = a + Vector((rh.uniform(-5, 5), rh.uniform(-4, 4), rh.uniform(3.0, 8.5)))
    mid = a.lerp(b, 0.55) + Vector((rh.uniform(-1.5, 1.5), rh.uniform(-1.5, 1.5), 0))
    for j, (p, q) in enumerate(((a, mid), (mid, b))):
        heap.append(cyl(f'beam{k}_{j}', p, q, 0.22, 0.18, IRON_B, n=5, parent=aft))
for ob in heap:
    hide_at(ob, FG + 1, f_show=FG + 1)

# ---- people as Ep 1 sprite cards (CARDS=1, render/cards_hook.py): the watch on deck in the calm, rowers in the boats.
# Standing or seated only (the Ep 1 cards keep the old facing logic: no walks). They breathe and sway (card_poses).
CARDS = bool(os.environ.get('CARDS'))
PGp = H['PG']
PGp['COSTUMES'].setdefault('marine', dict(PGp['COSTUMES']['sailor']))   # (the kit has no marine; the card draws c_marine)
CP = {'__name__': 'card_poses'}
exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
CARD_EM = {}                                                   # card name -> emission (night: the hook's 0.45 glows)


def card_person(name, costume, parent, loc, face, cell=None, em=0.2, k=0, sway=0.0):
    """a kit person (swapped for its card at render) hung on `parent`, facing the angle `face` (radians, in the
    parent's frame: 0 = its +x)"""
    root, arm = PGp['person'](name, costume, (0, 0, 0), math.degrees(face + math.pi / 2) - 180.0)
    PGp['stand'](arm, 2, breathe=False)
    root.parent = parent
    root.location = loc
    rule = dict(breath=(0.008 + 0.003 * (k % 3), 3.2 + 0.4 * (k % 4), k * 1.3))
    if sway:
        rule['roll'] = (sway, 4.5 + 0.5 * (k % 3), k * 0.9)
    if cell:
        rule.update(cell=cell, flip='face')
    POSE[name] = rule
    CARD_EM['card_' + name] = em
    return root


if CARDS and SHOT in ('calm', 'blast'):
    # the anchor watch after taps, on the starboard side the cameras see: two seamen at the rail, the marine sentry
    # on the quarterdeck, the officer of the deck on the after bridge. Gone with the flash (no figures after it).
    for nm, cos, loc, face, sw in (('deck_s0', 'sailor', (fx(0.30), -7.3, ZD), -math.pi / 2, 1.0),
                                   ('deck_s1', 'sailor', (fx(0.335), -6.6, ZD), -math.pi * 0.8, 0.8),
                                   ('deck_m0', 'marine', (fx(0.07), -3.2, ZD), -math.pi / 2, 0.0),
                                   ('deck_o0', 'officer', (fx(0.4), -4.6, HD + 2.2), -math.pi / 2, 0.6)):
        r_ = card_person(nm, cos, aft, loc, face, em=0.22, k=len(CARD_EM), sway=sw)
        bake(r_, 'hide_render', [0, FG], [0, 1])

# rescue boats (shot 'sink'): ship's boats rowed in from the Alfonso XII and the City of Washington, a lantern in each
BOATS = []


def rowboat(name, Lb=7.6, Bb=2.1, rowers=4, hull='#3b3632'):
    rootb = empty(name, (0, 0, 0))
    rows = []
    for k in range(9):
        u = k / 8
        w = Bb / 2 * math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.7
        xx = -Lb / 2 + Lb * u
        zz = 0.9 + 0.25 * (abs(u - 0.5) * 2) ** 2
        rows.append([(xx, -w, zz), (xx, -w * 0.7, 0.15), (xx, 0, -0.2), (xx, w * 0.7, 0.15), (xx, w, zz)])
    verts = [v for r in rows for v in r]
    faces = [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(8) for i in range(4)]
    mesh_from(name + '_hull', verts, faces, hull, parent=rootb)
    oars = []
    for k in range(rowers):
        x = -Lb * 0.28 + k * Lb * 0.17
        if CARDS:                                              # a seaman card in the rowing drawing (c_seaman pa1)
            card_person(f'{name}_m{k}', 'sailor', rootb, (x, 0.0, 0.1), 0.0, cell='pa1', em=0.12, k=k)
        else:
            box(f'{name}_m{k}', x - 0.22, -0.25, 0.5, x + 0.22, 0.25, 1.35, '#1d1b1a', parent=rootb)
            ico(f'{name}_h{k}', (x - 0.05, 0, 1.55), 0.17, '#1d1b1a', 1, parent=rootb)
        for s in (-1, 1):
            pv = empty(f'{name}_oarpv{k}{s}', (x + 0.2, s * Bb * 0.48, 0.95), parent=rootb)
            cyl(f'{name}_oar{k}{s}', (0, 0, 0), (0, s * 3.4, -0.9), 0.05, 0.05, '#6b5a44', n=4, parent=pv)
            oars.append((pv, s))
    if CARDS:                                                  # an officer at the tiller (c_lieutenant pa1, seated)
        card_person(f'{name}_cox', 'officer', rootb, (Lb * 0.34, 0.0, 0.1), math.pi, cell='pa1', em=0.12, k=5)
    else:
        box(f'{name}_cox', Lb * 0.36 - 0.2, -0.25, 0.5, Lb * 0.36 + 0.2, 0.25, 1.4, '#1d1b1a', parent=rootb)
        ico(f'{name}_coxh', (Lb * 0.36, 0, 1.6), 0.17, '#1d1b1a', 1, parent=rootb)
    cyl(f'{name}_pole', (-Lb * 0.46, 0, 0.8), (-Lb * 0.46, 0, 2.4), 0.04, 0.04, '#3a3934', n=4, parent=rootb)
    lan = glow(ico(f'{name}_lantern', (-Lb * 0.46, 0, 2.5), 0.2, '#f2c45a', 1, parent=rootb), '#f2c45a', 4)
    ld = bpy.data.lights.new(name + '_lamp', 'POINT')
    ld.energy, ld.color, ld.shadow_soft_size, ld.specular_factor = 220.0, (1.0, 0.75, 0.42), 0.3, 0.05
    lo = bpy.data.objects.new(name + '_lamp', ld)
    sc.collection.objects.link(lo)
    lo.parent, lo.location = rootb, (-Lb * 0.46, 0, 2.2)
    return rootb, oars, ld


if SHOT == 'sink':
    # (start, end) on the water, launch time te; they row toward the wreck's port side and stern
    for k, (p0, p1, sp) in enumerate(((-BOW * 66 - STBD * 44, -BOW * 26 - STBD * 16, 2.2),
                                      (-BOW * 84 - STBD * 12, -BOW * 40 - STBD * 4, 2.0),
                                      (-BOW * 34 - STBD * 58, -BOW * 12 - STBD * 22, 1.9),
                                      (BOW * 28 - STBD * 52, BOW * 8 - STBD * 20, 1.8))):
        BOATS.append((rowboat(f'rescue{k}', hull=('#3b3632', '#4a4038', '#3b3632', '#e0dccd')[k]), Vector(p0), Vector(p1), sp, k))

# ================================================================ the finishing pass (havana.py's own)
exec(compile(part2, H['__file__'], 'exec'), H)
sys.argv = saved_argv

# ================================================================ motion and the event (materials made after the pass)
FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
M_FIRE = fxmat('fx_fire', 6.0)
M_GLOW = fxmat('fx_glow', 2.5)
M_SPRAY = fxmat('fx_spray', 1.4)
M_EMBER = fxmat('fx_ember', 9.0, blend=False)
M_SMOKE = FX['soft_mat']('fx_smoke', '#e39a5a', '#1d1a1e', lo=0.02, hi=1.6, feather=0.5, rim=0.06, shadows=False)
M_SMOKE_HOT = FX['soft_mat']('fx_smoke_hot', '#f0b070', '#3a2a26', lo=0.02, hi=2.5, feather=0.5, rim=0.1, shadows=False)
M_BEAM = None

# ---- the night's lamps: the ship's flicker, then go out at the flash; other ships' lamps ride their hulls
LAMP_SPEC = H['LAMP_SPEC']
_lm = {}
lamps_ship, lamps_other = [], []
for i, (p, kind) in enumerate(LAMPS):
    ob = bpy.data.objects.get(f'lamp{i}')
    if ob is None:
        continue
    colr, st, r, refl = LAMP_SPEC[kind]
    if kind.startswith('ship_'):
        if st not in _lm:
            _lm[st] = fxmat(f'fx_lamp{st}', st, blend=False)
        setmat(ob, _lm[st])
        ob.color = rgba(colr)
        lamps_ship.append((ob, colr, kind))
    elif kind in ('mast', 'win'):
        lamps_other.append(ob)
rl = random.Random(9)
for ob, colr, kind in lamps_ship:
    ph, rate = rl.uniform(0, 6.28), rl.uniform(3.0, 9.0)
    dip = rl.random() < 0.25
    vals = []
    for f in KF:
        t = f / FPS
        te = te_of(f)
        k = 0.88 + 0.12 * math.sin(t * rate + ph) + (0.0 if not dip else -0.45 * (math.sin(t * 1.7 + ph) > 0.93))
        if te >= 0:                                            # the flash kills them: a brief surge, then gone (aft lamps last 0.4 s)
            k = 0.0 if te > (0.4 if kind == 'ship_deck' else 0.12) else 1.5
        vals.append(rgba(colr, k))
    bake(ob, 'color', KF, vals)
    hide_at(ob, FG + 12)

STEAMERS = [o for o in bpy.data.objects if o.type == 'EMPTY' and (o.name in ('city_of_washington', 'alfonso_xii', 'legazpi') or o.name.startswith(('coaster', 'schooner')))]
bpy.context.view_layer.update()
for ob in lamps_other:                                          # hang each lamp on the nearest hull so it rocks with it
    p = ob.matrix_world.translation if ob.data.vertices else ob.location
    c = sum((v.co for v in ob.data.vertices), Vector()) / max(1, len(ob.data.vertices))
    best = min(STEAMERS, key=lambda s: (s.matrix_world.translation.xy - c.xy).length)
    if (best.matrix_world.translation.xy - c.xy).length < 60:
        mw = ob.matrix_world.copy()
        ob.parent = best
        ob.matrix_parent_inverse = best.matrix_world.inverted()

# ---- the swell: a ring wave out from the blast across the near water (Wave modifier), and the boats ride it
SWELL_V = 62.0                                                 # m/s
near = bpy.data.objects['water_near']
wc = empty('swell_centre', (C.x, C.y, 0))
wv = near.modifiers.new('swell_ring', 'WAVE')
wv.use_x = wv.use_y = True
wv.use_normal = False
wv.start_position_object = wc
wv.time_offset = FG
wv.speed = SWELL_V / FPS
wv.height = 1.3
wv.width = 14.0
wv.narrowness = 1.2
wv.damping_time = 150
# one ring, not a train: the modifier's default is cyclic, which kept 1.3 m ripples racing through the 4.4 m facets for
# the rest of the sequence and made the water strobe in burn and sink (Ellis: "flickery at the end")
wv.use_cyclic = False
wv.lifetime, wv.damping_time = 120, 48
wv.falloff_radius = 0.0
for s in STEAMERS:
    d = (s.matrix_world.translation.xy - C.xy).length
    ta = d / SWELL_V
    A = math.radians(min(5.5, 1100.0 / max(60.0, d)))
    rz = s.rotation_euler[2]
    loc0 = s.location.copy()
    ph = rnd.uniform(0, 6.28)
    rots, locs = [], []
    for f in KF:
        t, te = f / FPS, te_of(f)
        rx = math.radians(0.35) * math.sin(t * 0.9 + ph)          # the calm: a slow oily roll
        ry = math.radians(0.15) * math.sin(t * 0.6 + ph * 2)
        dz = 0.06 * math.sin(t * 1.1 + ph)
        u = te - ta
        if u > 0:
            env = math.exp(-u / 3.2) * min(1.0, u / 0.35)
            rx += A * env * math.sin(u * 2 * math.pi / 2.7)
            ry += A * 0.45 * env * math.sin(u * 2 * math.pi / 2.7 + 1.2)
            dz += 0.9 * A / math.radians(5.5) * env * math.sin(u * 2 * math.pi / 2.7 + 0.6)
        rots.append((rx, ry, rz))
        locs.append(loc0 + Vector((0, 0, dz)))
    bake(s, 'rotation_euler', KF, rots)
    bake(s, 'location', KF, locs)

# ---- the Morro's light: a long pale beam sweeping round over the channel; the lantern flares as it passes the eye
MX, MY = H['MX'], H['MY']
LANT = Vector((MX - 40, MY + 10, 55.3))
bm = bmesh.new()
BL, BR0, BR1, NB = 2600.0, 1.2, 70.0, 10
ring0 = [bm.verts.new((0, BR0 * math.cos(2 * math.pi * k / NB), BR0 * math.sin(2 * math.pi * k / NB))) for k in range(NB)]
ring1 = [bm.verts.new((BL, BR1 * math.cos(2 * math.pi * k / NB), BR1 * 0.45 * math.sin(2 * math.pi * k / NB))) for k in range(NB)]
for k in range(NB):
    bm.faces.new((ring0[k], ring0[(k + 1) % NB], ring1[(k + 1) % NB], ring1[k]))
me = bpy.data.meshes.new('morro_beam')
bm.to_mesh(me)
bm.free()
beam = bpy.data.objects.new('morro_beam', me)
sc.collection.objects.link(beam)
M_BEAM = bpy.data.materials.new('fx_beam')
M_BEAM.use_nodes = True
nt = M_BEAM.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
fall = nt.nodes.new('ShaderNodeMapRange')
fall.inputs['From Min'].default_value, fall.inputs['From Max'].default_value = 0.0, 1.0
fall.inputs['To Min'].default_value, fall.inputs['To Max'].default_value = 0.30, 0.0
fall.interpolation_type = 'SMOOTHSTEP'
nt.links.new(sep.outputs['X'], fall.inputs['Value'])
lw = nt.nodes.new('ShaderNodeLayerWeight')
lw.inputs['Blend'].default_value = 0.35
mul = nt.nodes.new('ShaderNodeMath')
mul.operation = 'MULTIPLY'
nt.links.new(fall.outputs['Result'], mul.inputs[0])
nt.links.new(lw.outputs['Facing'], mul.inputs[1])
inv = nt.nodes.new('ShaderNodeMath')
inv.operation = 'SUBTRACT'
inv.inputs[0].default_value = 1.0
nt.links.new(lw.outputs['Facing'], inv.inputs[1])
mul2 = nt.nodes.new('ShaderNodeMath')
mul2.operation = 'MULTIPLY'
nt.links.new(fall.outputs['Result'], mul2.inputs[0])
nt.links.new(inv.outputs[0], mul2.inputs[1])
em = nt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = lin('#f4ecd2')
em.inputs['Strength'].default_value = 1.6
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(mul2.outputs[0], mx.inputs['Fac'])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(em.outputs[0], mx.inputs[2])
o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(mx.outputs[0], o.inputs['Surface'])
M_BEAM.blend_method, M_BEAM.shadow_method, M_BEAM.show_transparent_back = 'BLEND', 'NONE', True
M_BEAM.use_backface_culling = False
beam.data.materials.append(M_BEAM)
beam.visible_shadow = False
beam.location = LANT
BEAM_PER = 9.0
to_eye = math.atan2(EYE.y - LANT.y, EYE.x - LANT.x)
yaws = []
for f in CF:
    yaws.append((0, math.radians(1.6), to_eye + math.radians(70) - 2 * math.pi * (f / FPS) / BEAM_PER))
bake(beam, 'rotation_euler', CF, yaws, 'LINEAR')
# when the sweep comes round to the lens the 2.6 km cone passed over the camera and washed the water in a broad wedge
# for three frames (the spike at the end of 'sink'): the beam is drawn short as it points this way
d_eye = (Vector((EYE.x, EYE.y, 0)) - Vector((LANT.x, LANT.y, 0))).length
bsc = []
for f, (_, _, yw) in zip(CF, yaws):
    dv = (yw - to_eye + math.pi) % (2 * math.pi) - math.pi
    short = min(1.0, 0.5 * d_eye / BL)
    k = 1.0 - (1.0 - short) * math.exp(-(dv / 0.45) ** 2)
    bsc.append((k, 1.0, 1.0))
bake(beam, 'scale', CF, bsc, 'LINEAR')
lant = min((o for o in bpy.data.objects if o.name.startswith('lamp') and o.type == 'MESH'), key=lambda o: (o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)) - LANT).length)
sc0 = lant.scale.copy()
fl_ = []
for f, (_, _, yw) in zip(CF, yaws):
    dv = (yw - to_eye + math.pi) % (2 * math.pi) - math.pi
    k = 1.0 + 2.2 * math.exp(-(dv / 0.16) ** 2)
    fl_.append((k, k, k))
lant.data.transform(Matrix.Translation(-(sum((v.co for v in lant.data.vertices), Vector()) / len(lant.data.vertices))))
lant.location = LANT
bake(lant, 'scale', CF, fl_, 'LINEAR')

# ---- the water: a shimmer of pale glints that come and go (the overcast and the town's lamps on the swell)
rg = random.Random(31)
SL = H['slivers']
for gi in range(3):
    ob = setmat(SL(f'shimmer{gi}', 70, '#7d9a98', 50 + gi, -260, 260, -260, 260, EYE, z=0.25), M_GLOW)
    ph = gi * 2.1
    bake(ob, 'color', KF, [rgba('#6f8c8c', 1.0, 0.18 + 0.16 * math.sin(f / FPS * 0.6 + ph) ** 2) for f in KF], 'LINEAR')


# ================================================================ the explosion
def spiky(name, r, seed, spike):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    r2 = random.Random(seed)
    for v in bm.verts:
        k = 0.72 + (spike * (0.35 + r2.random()) if r2.random() < 0.34 else -0.1 * r2.random())
        v.co = Vector((v.co.x * k, v.co.y * k, (v.co.z * 0.5 + 0.5) * k * 1.5 - 0.15)) * r
    return CG['obj_from_bm'](name, bm, '#ffffff')


def puff_mesh(name, seed, m, sub=2):
    rr = random.Random(seed)
    bm = bmesh.new()
    FX['_ball'](bm, (0, 0, 0), 1.0, (1.0, 1.0, 0.9), rr, sub)
    for j in range(2):
        a = rr.uniform(0, 2 * math.pi)
        FX['_ball'](bm, (0.55 * math.cos(a), 0.55 * math.sin(a), rr.uniform(-0.2, 0.35)), rr.uniform(0.55, 0.75), (1, 1, 0.9), rr, sub)
    return FX['_obj'](name, bm, m)


HEAT = [(0.0, '#fff6dc'), (0.12, '#ffe08a'), (0.35, '#ffb040'), (0.7, '#f06a22'), (1.2, '#b8361a'), (1.9, '#5a1c14')]


def heat_col(age, k=1.0, a=1.0):
    for (a0, c0), (a1, c1) in zip(HEAT, HEAT[1:]):
        if age <= a1:
            u = clamp((age - a0) / (a1 - a0))
            x, y = lin(c0), lin(c1)
            return (x[0] + (y[0] - x[0]) * u) * k, (x[1] + (y[1] - x[1]) * u) * k, (x[2] + (y[2] - x[2]) * u) * k, a
    c = lin(HEAT[-1][1])
    return c[0] * k, c[1] * k, c[2] * k, a


def fireball(tag, centre, t0, n, R, rise, seed, size=1.0):
    """an expanding, rising ball of fire puffs, each burning out into a smoke puff that keeps rising"""
    rr = random.Random(seed)
    for k in range(n):
        el = rr.uniform(-0.15, 1.35)
        az = rr.uniform(0, 2 * math.pi)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el) * 0.8))
        dist = R * rr.uniform(0.25, 1.0)
        s0 = size * rr.uniform(3.0, 6.5)
        life = rr.uniform(1.0, 2.0)
        hot = setmat(puff_mesh(f'{tag}_fire{k}', seed * 100 + k, M_FIRE, sub=1), M_FIRE)
        smk = puff_mesh(f'{tag}_smoke{k}', seed * 100 + k + 50, M_SMOKE_HOT if k % 3 else M_SMOKE, sub=1)
        hl, hs, hc, sl, ss, scl = [], [], [], [], [], []
        for f in KF:
            t = te_of(f) - t0
            if t < 0:
                hl.append(centre); hs.append((0.001,) * 3); hc.append((0, 0, 0, 0))
                sl.append(centre); ss.append((0.001,) * 3); scl.append((1, 1, 1, 0))
                continue
            out = d * dist * (1 - math.exp(-t / 0.28))
            up = rise * (1 - math.exp(-t / 1.6)) + 2.2 * t
            p = centre + out + Vector((0, 0, up)) + Vector((math.sin(t * 1.3 + k), math.cos(t * 1.1 + k), 0)) * 0.6 * t
            r = s0 * (0.35 + 1.4 * (1 - math.exp(-t / 0.45)) + 0.12 * t)
            a_f = clamp(1.0 - (t - life * 0.7) / (life * 0.5))
            hl.append(p); hs.append((r, r, r * 0.9)); hc.append(heat_col(t / life * 1.6, 1.0, a_f))
            a_s = clamp((t - life * 0.45) / 0.6) * clamp(1.0 - (t - 9.0) / 4.0)
            sl.append(p + Vector((0, 0, r * 0.2))); ss.append((r * 1.12, r * 1.12, r)); scl.append((1, 1, 1, a_s * 0.95))
        bake(hot, 'location', KF, hl); bake(hot, 'scale', KF, hs); bake(hot, 'color', KF, hc)
        bake(smk, 'location', KF, sl); bake(smk, 'scale', KF, ss); bake(smk, 'color', KF, scl)


def burst(tag, centre, t0, R, seed, dur=0.42):
    """the graphic burst of Ep 1 (cut-paper spikes, layered toward the eye), blooming and gone in a few frames"""
    te_eye = (EYE - centre).normalized()
    for j, (col, rk, push) in enumerate((('#d4732c', 1.0, 0.0), ('#ffcf5a', 0.72, 1.3), ('#fff6dc', 0.45, 2.4))):
        ob = setmat(spiky(f'{tag}_burst{j}', 1.0, seed + j, 1.0 - 0.1 * j), M_FIRE)
        ob.location = centre + te_eye * push * R * 0.5
        sz, cl = [], []
        for f in KF:
            t = te_of(f) - t0
            if t < 0 or t > dur:
                sz.append((0.001,) * 3); cl.append((0, 0, 0, 0)); continue
            u = t / dur
            s = R * rk * (0.55 + 0.9 * (1 - (1 - u) ** 2))
            sz.append((s, s, s * (1 + 0.4 * u))); cl.append(rgba(col, 1.0, 1.0 - u ** 2))
        bake(ob, 'scale', KF, sz); bake(ob, 'color', KF, cl)


burst('b0', C, 0.0, 16.0, 1, dur=0.4)
fireball('fb0', C, 0.0, 40, 22.0, 52.0, 1, size=2.0)
for i, (t0, loc, s) in enumerate(SECOND):
    cw = MW @ loc
    burst(f'b{i + 1}', cw, t0, 13.0 * s, 10 + i * 3, dur=0.34)
    fireball(f'fb{i + 1}', cw, t0, int(16 * s + 5), 13.0 * s, 30.0 * s, 20 + i, size=1.3 * s + 0.4)

# ---- the light of it: one big warm point light (flash, secondaries, the fireball's glow), the sky and the exposure
ld = bpy.data.lights.new('blast_light', 'POINT')
ld.color, ld.shadow_soft_size, ld.specular_factor = (1.0, 0.78, 0.5), 8.0, 0.04
ld.use_contact_shadow = False
bl = bpy.data.objects.new('blast_light', ld)
sc.collection.objects.link(bl)
bl.location = C + Vector((0, 0, 16))


def blast_energy(te):
    if te < 0:
        return 0.0
    e = 4.0e7 * math.exp(-te / 0.16) + 3.0e6 * math.exp(-te / 1.3)
    for t0, _, s in SECOND:
        u = te - t0
        if u >= 0:
            e += 1.6e7 * s * math.exp(-u / 0.12)
    return e


bake(ld, 'energy', CF, [blast_energy(te_of(f)) for f in CF], 'LINEAR')
bake(ld, 'color', CF, [((1.0, 0.95, 0.85) if 0 <= te_of(f) < 0.1 else (1.0, 0.74, 0.45)) for f in CF], 'CONSTANT')
bake(bl, 'location', CF, [C + Vector((0, 0, 16 + 30 * (1 - math.exp(-max(0, te_of(f)) / 1.4)))) for f in CF], 'LINEAR')


def flash_k(te):
    if te < 0:
        return 0.0
    k = math.exp(-te / 0.14)
    for t0, _, s in SECOND:
        u = te - t0
        if u >= 0:
            k += 0.45 * s * math.exp(-u / 0.1)
    return k


bake(sc, 'view_settings.exposure', CF, [0.9 * flash_k(te_of(f)) for f in CF], 'LINEAR')
# (EEVEE legacy ignores visible_shadow: with the 40-degree soft night sun aimed down some of these lenses, the faceted
# overcast banks 9 km out shadowed the whole ship. Flat emissive things cast no shadow here.)
for m in bpy.data.materials:
    if m.use_nodes and any(n.type == 'EMISSION' for n in m.node_tree.nodes) and not m.name.startswith('card_'):
        m.shadow_method = 'NONE'
for m in {s.material for o in bpy.data.objects if o.name.startswith(('ncloud', 'cityglow')) for s in o.material_slots}:
    e = [n for n in m.node_tree.nodes if n.type == 'EMISSION'][0]
    bake(m.node_tree, 'nodes["%s"].inputs[1].default_value' % e.name, CF,
         [1.0 + 7.0 * flash_k(te_of(f)) + 0.5 * smooth(te_of(f) / 2.0) for f in CF], 'LINEAR')

# ---- the shock ring racing out over the water, and the skirt of spray thrown up round the hull
bm = bmesh.new()
NR = 72
vi = [bm.verts.new((0.93 * math.cos(2 * math.pi * k / NR), 0.93 * math.sin(2 * math.pi * k / NR), 0)) for k in range(NR)]
vo = [bm.verts.new((1.0 * math.cos(2 * math.pi * k / NR), 1.0 * math.sin(2 * math.pi * k / NR), 0)) for k in range(NR)]
for k in range(NR):
    bm.faces.new((vi[k], vo[k], vo[(k + 1) % NR], vi[(k + 1) % NR]))
ring = CG['obj_from_bm']('shock_ring', bm, '#ffffff')
setmat(ring, M_GLOW)
ring.location = (C.x, C.y, 0.45)
bake(ring, 'scale', CF, [((14 + 210 * max(0, te_of(f)) ** 0.8),) * 2 + (1,) for f in CF], 'LINEAR')
bake(ring, 'color', CF, [rgba('#f6e7c4', 1.0, (0.85 * (1 - te_of(f) / 1.3) ** 1.5) if 0 <= te_of(f) < 1.3 else 0.0) for f in CF], 'LINEAR')
bm = bmesh.new()
NS = 40
rs = random.Random(4)
lo_ = [bm.verts.new((math.cos(2 * math.pi * k / NS), math.sin(2 * math.pi * k / NS), 0)) for k in range(NS)]
hi_ = [bm.verts.new((1.15 * math.cos(2 * math.pi * (k + 0.5) / NS), 1.15 * math.sin(2 * math.pi * (k + 0.5) / NS), rs.uniform(0.55, 1.0))) for k in range(NS)]
for k in range(NS):
    bm.faces.new((lo_[k], lo_[(k + 1) % NS], hi_[k]))
skirt = setmat(CG['obj_from_bm']('spray_skirt', bm, '#ffffff'), M_SPRAY)
skirt.location = (C.x, C.y, 0.0)
sk_s, sk_c = [], []
for f in KF:
    t = te_of(f)
    if t < 0:
        sk_s.append((0.001,) * 3); sk_c.append((0, 0, 0, 0)); continue
    r = 10 + 34 * (1 - math.exp(-t / 0.5))
    h = 13 * math.sin(math.pi * clamp(t / 2.0)) ** 0.7
    sk_s.append((r, r, max(0.01, h))); sk_c.append(rgba('#efe4cc', 1.0, 0.4 * clamp(1 - (t - 0.8) / 0.9)))
bake(skirt, 'scale', KF, sk_s); bake(skirt, 'color', KF, sk_c)

# ---- debris: plates and fragments thrown up in arcs, falling back into the harbor with a splash each
rd = random.Random(77)
G_ = 9.8
for k in range(56):
    src_t, src = (0.0, C) if k < 40 else (SECOND[k % 3][0], MW @ SECOND[k % 3][1])
    hot = k % 4 == 0
    if hot:
        ob = setmat(ico(f'deb{k}', (0, 0, 0), 1.0, '#ffffff', 1, (1.4, 0.6, 0.8), seed=k), M_EMBER)
        ob.color = rgba('#ffb040')
        sz = rd.uniform(0.35, 0.8)
    elif k % 3 == 0:
        w = rd.uniform(1.5, 3.5)
        ob = box(f'deb{k}', -w / 2, -w * 0.35, -0.08, w / 2, w * 0.35, 0.08, rd.choice((IRON_B, PLATE_W, PLATE_S)))
        sz = 1.0
    else:
        ob = ico(f'deb{k}', (0, 0, 0), rd.uniform(0.5, 1.3), rd.choice((IRON_B, IRON_R, '#3a3532')), 1, (1.5, 0.8, 0.6), seed=k)
        sz = 1.0
    az = rd.uniform(0, 2 * math.pi)
    el = math.radians(rd.uniform(38, 84))
    sp = rd.uniform(16, 40) * (0.7 if k >= 40 else 1.0)
    v = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * sp
    p0 = src + Vector((rd.uniform(-3, 3), rd.uniform(-3, 3), rd.uniform(0, 4)))
    t_land = (v.z + math.sqrt(v.z ** 2 + 2 * G_ * p0.z)) / G_
    w_ = Vector((rd.uniform(-9, 9), rd.uniform(-9, 9), rd.uniform(-6, 6)))
    locs, scs, rots = [], [], []
    for f in KF:
        t = te_of(f) - src_t
        if t < 0.02 or t > t_land:
            locs.append(p0); scs.append((0.001,) * 3); rots.append((0, 0, 0)); continue
        locs.append(p0 + v * t + Vector((0, 0, -0.5 * G_ * t * t)))
        scs.append((sz,) * 3)
        rots.append(tuple(w_ * t))
    bake(ob, 'location', KF, locs); bake(ob, 'scale', KF, scs); bake(ob, 'rotation_euler', KF, rots)
    # the splash where it lands
    lp = p0 + v * t_land + Vector((0, 0, -0.5 * G_ * t_land ** 2))
    if (Vector((lp.x, lp.y)) - Vector((C.x, C.y))).length < 6:
        continue
    bm = bmesh.new()
    n_ = 7
    r3 = random.Random(k)
    base = [bm.verts.new((0.5 * math.cos(2 * math.pi * j / n_), 0.5 * math.sin(2 * math.pi * j / n_), 0)) for j in range(n_)]
    tip = bm.verts.new((r3.uniform(-0.1, 0.1), r3.uniform(-0.1, 0.1), 1.0))
    for j in range(n_):
        bm.faces.new((base[j], base[(j + 1) % n_], tip))
    for j in range(5):                                           # the crown: little spikes leaning out
        a = 2 * math.pi * j / 5 + r3.uniform(-0.3, 0.3)
        b0 = Vector((0.7 * math.cos(a), 0.7 * math.sin(a), 0))
        bv = [bm.verts.new(b0 + Vector((0.18 * math.cos(a + math.pi / 2), 0.18 * math.sin(a + math.pi / 2), 0))),
              bm.verts.new(b0 - Vector((0.18 * math.cos(a + math.pi / 2), 0.18 * math.sin(a + math.pi / 2), 0))),
              bm.verts.new(b0 * 1.6 + Vector((0, 0, 0.45)))]
        bm.faces.new(bv)
    spl = setmat(CG['obj_from_bm'](f'splash{k}', bm, '#ffffff'), M_SPRAY)
    spl.location = (lp.x, lp.y, 0.1)
    H_ = rd.uniform(2.5, 7.0) * (0.5 if hot else 1.0)
    ss, sc_ = [], []
    for f in KF:
        u = te_of(f) - src_t - t_land
        if u < 0 or u > 1.4:
            ss.append((0.001,) * 3); sc_.append((0, 0, 0, 0)); continue
        h = H_ * (u / 0.18 if u < 0.18 else max(0.05, 1 - (u - 0.18) / 1.2) ** 0.8)
        wdt = H_ * 0.35 * (1 + u * 0.8)
        ss.append((wdt, wdt, h)); sc_.append(rgba('#eadfc8', 1.0, 0.85 * clamp(1 - (u - 0.6) / 0.8)))
    bake(spl, 'scale', KF, ss); bake(spl, 'color', KF, sc_)


# ================================================================ the burning: flames on the wreck, the smoke column, embers
def flame_mesh(name, seed, n=4):
    rr = random.Random(seed)
    verts, faces = [], []
    for j in range(n):
        cx, cy = rr.uniform(-0.45, 0.45), rr.uniform(-0.45, 0.45)
        r = rr.uniform(0.25, 0.45)
        h = rr.uniform(0.6, 1.0)
        a0 = rr.uniform(0, 6.28)
        b = len(verts)
        for q in range(3):
            a = a0 + q * 2 * math.pi / 3
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0.0))
        verts.append((cx + rr.uniform(-0.25, 0.25), cy + rr.uniform(-0.25, 0.25), h))
        faces += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]
    return mesh_from(name, verts, faces, '#ffffff')


# fires: (ship-local point, size, start te). The heap burns hardest; the midship house and boats catch; the rest smaller
FIRES = [((fx(0.635), 0.0, ZD + 6.0), 7.0, 0.5), ((fx(0.66), -3.5, ZD + 3.5), 5.5, 0.7), ((fx(0.61), 3.5, ZD + 4.5), 5.0, 0.9),
         ((fx(0.68), 2.0, ZD + 1.5), 4.5, 0.6), ((fx(0.585), -4.0, HD + 0.5), 4.0, 1.6), ((fx(0.6), 0.0, HD + 2.5), 4.2, 2.2),
         ((fx(0.555), 5.5, HD + 2.6), 3.2, 3.0), ((fx(0.53), -5.0, HD + 1.0), 3.0, 4.0), ((fx(0.65), 6.0, ZD + 2.0), 3.6, 1.2),
         ((fx(0.7), -1.0, ZD + 0.5), 3.8, 0.8)]
FLOATS = [(C + BOW * rr_ * 6 + STBD * ss_ * 9 + Vector((0, 0, -C.z)), sz_, t_) for rr_, ss_, sz_, t_ in
          ((0.4, 1.2, 2.6, 1.0), (1.6, -0.8, 2.2, 1.4), (-0.6, -1.6, 2.0, 1.8), (2.4, 0.6, 1.8, 2.4), (0.9, 2.2, 1.6, 2.0))]
rf = random.Random(5)
fire_pts = []                                                    # (world point at te, envelope) per key, for the lights


def fire_env(te, t0, z):
    """grows in after it catches, guttering out as the water reaches it"""
    if te < t0:
        return 0.0
    return smooth((te - t0) / 1.6) * clamp((z - 0.2) / 1.6)


for i, (loc, size, t0) in enumerate(FIRES + [(None, s, t) for _, s, t in FLOATS]):
    floating = loc is None
    for layer, (col, kscale, mm) in enumerate((('#f06a22', 1.0, M_FIRE), ('#ffc24a', 0.62, M_FIRE), ('#fff0c0', 0.33, M_FIRE))):
        ob = setmat(flame_mesh(f'fire{i}_{layer}', i * 10 + layer, n=5 - layer), mm)
        ph, rate = rf.uniform(0, 6.28), rf.uniform(9, 15)
        ls, ss, rs_, cs = [], [], [], []
        for f in KF:
            te = te_of(f)
            if floating:
                p = FLOATS[i - len(FIRES)][0] + Vector((0, 0, 0.15 + 0.12 * math.sin(te * 1.7 + i)))
                env = 0.0 if te < t0 else smooth((te - t0) / 1.0) * clamp(1 - (te - 9.0 - i) / 4.0)
            else:
                p = world_at(loc, te)
                env = fire_env(te, t0, p.z)
            fl = 1.0 + 0.18 * math.sin(te * rate * 0.5 + ph) + 0.04 * rf.uniform(-1, 1)
            s = size * kscale * max(0.001, env)
            ls.append(p + Vector((0, 0, -0.3)))
            ss.append((s * (1 + 0.03 * rf.uniform(-1, 1)), s * (1 + 0.03 * rf.uniform(-1, 1)), s * 1.9 * fl))
            rs_.append((0.03 * rf.uniform(-1, 1), 0.03 * rf.uniform(-1, 1), te * 0.3 + ph))
            cs.append(rgba(col, 1.0, 1.0 if env > 0.01 else 0.0))
            if layer == 0 and not floating:
                fire_pts.append((f, i, p, env * size))
        bake(ob, 'location', KF, ls, 'LINEAR'); bake(ob, 'scale', KF, ss, 'LINEAR'); bake(ob, 'rotation_euler', KF, rs_, 'LINEAR'); bake(ob, 'color', KF, cs)

# the fire's light: three warm lights over the heap and amidships, flickering; they sink with the wreck
for j, (idx, base_e) in enumerate(((0, 2.6e5), (5, 1.2e5), (3, 1.4e5))):
    ldf = bpy.data.lights.new(f'fire_light{j}', 'POINT')
    ldf.color, ldf.shadow_soft_size, ldf.specular_factor = (1.0, 0.55, 0.25), 4.0, 0.03
    lf = bpy.data.objects.new(f'fire_light{j}', ldf)
    sc.collection.objects.link(lf)
    loc, size, t0 = FIRES[idx]
    es, ps = [], []
    for f in KF:
        te = te_of(f)
        p = world_at(loc, te) + Vector((0, 0, 4.0))
        env = fire_env(te, t0, p.z - 4.0)
        es.append(base_e * env * (1.0 + 0.07 * math.sin(te * 2.3 + j) + 0.04 * math.sin(te * 5.1 + 2 * j) + 0.0 * rf.uniform(-1, 1)))
        ps.append(p)
    bake(ldf, 'energy', KF, es, 'LINEAR'); bake(lf, 'location', KF, ps)   # (smooth: a stepped random flicker strobed the water)

# the smoke column: puffs rising off the fires all the time, lit warm from below, cooling and darkening as they climb
WIND = Vector((0.25, 0.95, 0)).normalized() * 2.6
for k in range(int(15.0 / 0.16)):
    tb = 0.6 + k * 0.16 + rf.uniform(-0.05, 0.05)
    src = FIRES[k % 4]
    ob = puff_mesh(f'col{k}', 900 + k, M_SMOKE if k % 4 else M_SMOKE_HOT, sub=1)
    side = Vector((rf.uniform(-1, 1), rf.uniform(-1, 1), 0))
    rate, grow = rf.uniform(0.85, 1.15), rf.uniform(0.9, 1.25)
    ls, ss, cs = [], [], []
    for f in KF:
        te = te_of(f)
        a = te - tb
        if a < 0 or a > 16:
            ls.append(C); ss.append((0.001,) * 3); cs.append((1, 1, 1, 0)); continue
        p0 = world_at(src[0], tb)
        up = (13.0 * 5.5 * (1 - math.exp(-a / 5.5)) + 2.6 * a) * rate
        p = p0 + Vector((0, 0, up + 2.0)) + WIND * a + side * (1.5 + 0.9 * a)
        r = (4.0 + 2.6 * a) * grow
        al = clamp(a / 0.5) * clamp(1 - (a - 12) / 4) * 0.96
        ls.append(p); ss.append((r, r, r * 0.85)); cs.append((1, 1, 1, al))
    bake(ob, 'location', KF, ls); bake(ob, 'scale', KF, ss); bake(ob, 'color', KF, cs)

# embers: sparks drawn up off the fires on the heat, drifting downwind, burning out
for k in range(70):
    ob = setmat(mesh_from(f'ember{k}', [(0, 0, 0), (0.25, 0, 0.12), (0.05, 0.12, 0.4)], [(0, 1, 2)], '#ffffff'), M_EMBER)
    ob.color = rgba(rf.choice(('#ffb040', '#ffd27a', '#f07a28')))
    src = FIRES[k % 6]
    up, life, ph = rf.uniform(10, 30), rf.uniform(1.6, 3.4), rf.random()
    wob = rf.uniform(0, 6.28)
    off = Vector((rf.uniform(-4, 4), rf.uniform(-4, 4), 0))
    ls, ss = [], []
    for f in KF:
        te = te_of(f)
        if te < 0.9:
            ls.append(C); ss.append((0.001,) * 3); continue
        a = (te / life + ph) % 1.0
        p = world_at(src[0], te) + off + WIND * 1.6 * life * a + Vector((0.8 * math.sin(te * 3 + wob), 0.8 * math.cos(te * 2.3 + wob), up * a))
        env = fire_env(te, src[2], world_at(src[0], te).z)
        s = max(0.001, (1 - a) ** 0.7 * (0.7 + 0.3 * math.sin(te * 17 + wob)) * env)
        ls.append(p); ss.append((s, s, s))
    bake(ob, 'location', KF, ls); bake(ob, 'scale', KF, ss)

# firelight on the water: warm broken wedges between the fire and the eye, flickering (and the flash's own, brighter)
v_ = (Vector((EYE.x, EYE.y, 0)) - Vector((C.x, C.y, 0))).normalized()
t_ = Vector((-v_.y, v_.x, 0))
for g in range(8):
    quads = []
    for k in range(6):
        q = Vector((C.x - BOW.x * 12, C.y - BOW.y * 12, 0.3)) + v_ * (8 + rf.random() ** 1.6 * 70) + t_ * rf.uniform(-1, 1) * 22
        Lw, ww = rf.uniform(2.5, 8) * (1 + (q - C).length / 200), rf.uniform(0.3, 0.9)
        quads.append([q - t_ * Lw / 2, q + t_ * Lw / 2, q + t_ * Lw * 0.15 + v_ * ww * 2])
    ob = setmat(mesh_from(f'firewater{g}', [tuple(p) for qd in quads for p in qd], [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(len(quads))], '#ffffff'), M_GLOW)
    col = ('#ffd27a', '#f0a040', '#e06a28')[g % 3]
    ph, rate = rf.uniform(0, 6.28), rf.uniform(5, 11) * 0.22     # (slow: fast stepped pulses read as glitching water)
    cs = []
    for f in KF:
        te = te_of(f)
        if te < 0:
            cs.append((0, 0, 0, 0)); continue
        fk = min(1.0, 1.6 * flash_k(te))
        burn = smooth((te - 0.4) / 2.0) * (0.35 + 0.35 * max(0.0, math.sin(te * rate + ph))) * (1 - 0.5 * smooth((te - 10) / 4))
        cs.append(rgba(col, 1.0, 0.6 * clamp(fk + burn)))
    bake(ob, 'color', KF, cs, 'LINEAR')

# ---- rescue boats rowing in (shot 'sink'): oars sweep on a 1.7 s stroke, the boat surges with each pull, lanterns sway
for (rootb, oars, ldl), p0, p1, sp, k in BOATS:
    d = (p1 - p0)
    Lp = d.length
    d.normalize()
    yaw = math.atan2(d.y, d.x) + math.pi                       # (the boat's local +x is its stern: rowers face aft)
    ph = k * 0.7
    ls, rs_ = [], []
    for f in KF:
        te = te_of(f)
        tt = te - 9.0
        per = 1.7
        s = sp * tt - sp * 0.18 * per / (2 * math.pi) * math.cos(2 * math.pi * tt / per + ph)
        u = clamp(s / Lp, 0, 1.0)
        p = p0 + (p1 - p0) * u
        ls.append(p + Vector((0, 0, 0.05 * math.sin(te * 1.9 + k))))
        rs_.append((math.radians(2.0) * math.sin(te * 1.3 + k), math.radians(1.2) * math.sin(te * 1.7 + k), yaw))
    bake(rootb, 'location', KF, ls); bake(rootb, 'rotation_euler', KF, rs_)
    for pv, s in oars:
        rr_ = []
        for f in KF:
            a = 2 * math.pi * (te_of(f) - 9.0) / 1.7 + ph
            rr_.append((s * math.radians(10) * math.cos(a), 0, s * math.radians(28) * math.sin(a)))
        bake(pv, 'rotation_euler', KF, rr_)
    bake(ldl, 'energy', KF, [220.0 * (1 + 0.06 * math.sin(te_of(f) * 2.1 + k) + 0.0 * rf.uniform(-1, 1)) for f in KF], 'LINEAR')

# ================================================================ the camera: an eased move per shot, a shake at the blast
cam, tgt = sc.camera, bpy.data.objects['target']
(p0, l0, n0), (p1, l1, n1) = CAMS[SHOT]
if SHOT in ('burn', 'sink'):
    # (Ellis: the water flickered at the end.) The faceted, near-mirror water throws the fire back from each facet only
    # toward certain eye positions, so a moving camera made facets blink on and off frame to frame. These two shots now
    # hold the camera still and move by lens alone (a zoom changes no reflection), with the water a little less glossy.
    p1 = p0
    n1 = {'burn': 28.5, 'sink': 27.5}[SHOT]
    wb_ = mat(H['WATER']).node_tree.nodes.get('Principled BSDF')
    wb_.inputs['Roughness'].default_value = 0.16
rk = random.Random(3)
nz = [(rk.uniform(0, 6.28), rk.uniform(0, 6.28), rk.uniform(0, 6.28)) for _ in range(3)]


def shake(te):
    a = 0.0
    if te >= 0:
        a += 1.0 * math.exp(-te / 0.45)
    for t0, _, s in SECOND:
        if te >= t0:
            a += 0.4 * s * math.exp(-(te - t0) / 0.3)
    return a


cl, tl, ll = [], [], []
for f in CF:
    u = (f - G0) / max(1, G1 - G0)
    k = (0.5 - 0.5 * math.cos(math.pi * (0.06 + 0.88 * u)) - 0.0089) / 0.9822
    pos = p0.lerp(p1, k)
    look = l0.lerp(l1, k)
    lens = n0 + (n1 - n0) * k
    te = te_of(f)
    a = shake(te) * (1.0 if SHOT == 'blast' else 0.0)
    if a > 0.001:
        t = f / FPS
        jit = Vector(tuple(math.sin(t * w + nz[i][0]) + 0.5 * math.sin(t * w * 2.3 + nz[i][1]) for i, w in enumerate((37.0, 31.0, 43.0))))
        look = look + jit * 2.2 * a
        pos = pos + jit * 0.35 * a
    cl.append(pos); tl.append(look); ll.append(lens)
bake(cam, 'location', CF, cl, 'LINEAR')
bake(tgt, 'location', CF, tl, 'LINEAR')
bake(cam.data, 'lens', CF, ll, 'LINEAR')

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CX_)
if CARDS:
    CX_['install']()
CP['install']()
HG = CP['_hook']()
if HG:                                                         # night: the cards' own glow turned down (lamp- and fire-lit)
    _orig_upd = HG['_update']

    def _upd(frame):
        _orig_upd(frame)
        for c in HG['_state']['cards']:
            c['card'].visible_shadow = False                     # (an overcast night: the low soft sun smeared card shadows over the funnels)
            c['card'].data.materials[0].shadow_method = 'NONE'
            for n in c['card'].data.materials[0].node_tree.nodes:
                if n.type == 'EMISSION':
                    n.inputs['Strength'].default_value = CARD_EM.get(c['card'].name, 0.2)
    HG['_update'] = _upd
# the water's heave moved through its noise in 12 fps steps (havana.py): with the camera moving at 24 fps and the fire
# in it, every other frame the facets and their reflections jumped (Ellis: "flickery at the end"). Now continuous.
drift = bpy.data.objects['water_drift']
drift.animation_data_clear()
# (Ellis, Nov 28, second pass: still flickery -> the heave 5x slower and broader: fewer, smoother swells)
bake(drift, 'location', CF, [(0.24 * f / FPS, 0.1 * f / FPS, 0.8 * f / FPS) for f in CF], 'LINEAR')
swell_tex = bpy.data.textures['swell']
swell_tex.noise_scale, swell_tex.noise_depth = 70.0, 0
near.modifiers['swell'].strength = 1.1
ee = sc.eevee
ee.ssr_quality, ee.use_ssr_halfres = 1.0, False
sc.render.resolution_percentage = SCALE
sc.eevee.bloom_intensity = 0.16
sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', '32' if SHOT in ('burn', 'sink') else '16'))
print('MAINE built:', SHOT, 'objects', len(bpy.data.objects), flush=True)
FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else list(range(0, G1 - G0 + 1, int(os.environ.get('STEP', '1'))))
stills = bool(os.environ.get('STILLS'))
sub = os.path.join(OUT, '_stills' if stills else SHOT)
os.makedirs(sub, exist_ok=True)
for lf in FR:
    path = os.path.join(sub, f'{SHOT}_{lf:04d}.png' if stills else f'{lf:04d}.png')
    if not stills and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(G0 + lf)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', SHOT, lf, 'g', G0 + lf, round(time.time() - t, 2), flush=True)
