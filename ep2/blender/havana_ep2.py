# Ep 2, two daylight motion shots on the Ep 1 Havana harbor set (ep1/blender/havana.py, executed up to its finishing
# pass as maine_blast_ep2.py does, with the day look):
#   arrival  ch 5 "The battleship was the USS Maine." January 25, 1898, late morning: the Maine steams slowly in through
#            the channel past the Morro and its lighthouse, a pilot launch off her bow, harbor boats, gulls, flags, her
#            crew at the rail. 107 frames = the line's slot (ch 5 57.01 -> 59.47) + 1 s handle each end.
#   morro    ch 9 "On January 1st, 1899, Spain's flag came down over Havana ...". The upper battery of the Morro on a
#            bright morning: the Spanish flag comes down, the American flag goes up, a line of US infantry presents
#            arms, the Spanish detachment marches off through the gate. 416 frames = the slot (ch 9 12.07 -> end of
#            chapter + 0.6 s tail) + 1 s handle each end. Clip t = ch 9 time - 11.07.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/havana_ep2.py -- <out> [scale%] [shot]
#   (CARDS=1. Blender 4.1, EEVEE legacy.) Frames go to <out>/<shot>/0000.png ... (resumable)
#   FRAMES=a,b,c only these; STEP=n every n-th; FORCE=1 re-render; STILLS=1 -> <out>/_stills/<shot>_<f>.png; TOP=1 a plan view
#
# History notes (staged choices):
#   - The Maine entered Havana on the morning of 25 January 1898 with a Spanish harbor pilot aboard and moored to buoy
#     no. 4 (Sigsbee, The "Maine", 1899). Under way she wears the ensign; the Spanish flag at the fore is the courtesy
#     flag of the port. The 45-star flag (1896-1908). The jack is not flown under way.
#   - 1 January 1899: Spanish sovereignty ended at noon; the Spanish flag was hauled down over the Morro and the
#     Captain General's palace, and the American flag raised. The brief asks for bright morning light; the hour is staged.
#     The upper battery, its garitas, the gate and the guns are simplified stand-ins on the Ep 1 Morro.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.normpath(os.path.join(HERE, '..', '..', 'ep1', 'blender'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/havana')
SCALE = int(argv[1]) if len(argv) > 1 else 50
SHOT = argv[2] if len(argv) > 2 else os.environ.get('SHOT', 'arrival')
FPS = 24
NF = {'arrival': 107, 'morro': 416}[SHOT]
CARDS = bool(os.environ.get('CARDS'))
Z = Vector((0, 0, 1))

# ---------------------------------------------------------------- shot geometry (world metres, havana.py's layout)
# arrival: the channel runs from the mouth (north-west, between La Punta and the Morro) to the inner harbor (south-east)
CH_A, CH_B = Vector((-1060.0, 1700.0, 0)), Vector((-300.0, 830.0, 0))
CH_D = (CH_B - CH_A).normalized()                               # inbound
CH_S = Vector((CH_D.y, -CH_D.x, 0))                             # starboard of an inbound ship (south-west, Havana side)
SHIP_V = 2.4                                                    # m/s: dead slow in the channel
SHIP_MID = CH_A + CH_D * float(os.environ.get('SHIP_S', '444'))  # where she is at the middle of the clip
CAMP = Vector((-554.0, 1277.0, 4.2))                            # on the water, ahead of her and off her port bow
TO_SHIP = (SHIP_MID - CAMP) * Vector((1, 1, 0))
VR = Vector((TO_SHIP.y, -TO_SHIP.x, 0)).normalized()            # the view's right, on the water
MORRO_L = Vector((-970.0, 1860.0, 0))
ARR_B = math.radians(float(os.environ.get('ARR_B', '307.5')))       # the aim's compass bearing: between her and the Morro
ARR_LOOK = CAMP + Vector((math.sin(ARR_B), math.cos(ARR_B), 0)) * 300.0 + Z * 15.0
ARR_CAM = [(CAMP, ARR_LOOK, 35.0),
           (CAMP + VR * 6.0 + TO_SHIP.normalized() * 8.0 - Z * 0.3, ARR_LOOK + Z * 1.0, 36.5)]
# morro: a local frame on the top of havana's Morro (its big wall block): origin at the parapet line on the harbor side
MO = Vector((-870.0, 1800.0, 34.0))


def LM(x, y, z=0.0):
    return MO + Vector((x, y, z))


MOR_CAM = [(LM(6.5, 45.0, 4.3), LM(-7.0, 6.5, 6.9), 28.0),
           (LM(4.5, 40.5, 4.0), LM(-8.5, 7.5, 8.0), 29.5)]
CAM0 = {'arrival': ARR_CAM, 'morro': MOR_CAM}[SHOT]

# ================================================================ the Ep 1 harbor, built as it is (day)
os.environ['LOOK'] = 'day'
os.environ['CAM'] = 'shot_' + SHOT
os.environ['N'] = str(NF)
os.environ.pop('FLASH', None)
if SHOT == 'morro':
    os.environ['NO_MAINE'] = '1'                                # (the wreck is not in this view)
else:
    os.environ.pop('NO_MAINE', None)
src = open(os.path.join(EP1, 'havana.py'), encoding='utf-8').read()
i_fin = src.index('# ================================================================ the finishing pass')
i_end = src.index('sc.render.resolution_percentage = SCALE')
part1, part2 = src[:i_fin], src[i_fin:i_end]
assert part1.count('EYE = set_cam(CAMN)') == 1
part1 = part1.replace('EYE = set_cam(CAMN)', 'CAMS.update(EXTRA_CAMS)\nEYE = set_cam(CAMN)')
H = {'__file__': os.path.join(EP1, 'havana.py'), '__name__': 'havana',
     'EXTRA_CAMS': {'shot_' + SHOT: (CAM0[0][0], CAM0[0][1], CAM0[0][2])}}
saved_argv = sys.argv
sys.argv = [sys.argv[0], '--', OUT, str(SCALE), 'still']
exec(compile(part1, H['__file__'], 'exec'), H)
sc, M, CG, EYE = H['sc'], H['M'], H['CG'], H['EYE']
box, cyl, ico, mesh_from, empty, lin, mat, prism = (CG[k] for k in ('box', 'cyl', 'ico', 'mesh_from', 'empty', 'lin', 'mat', 'prism'))
emis, glow = H['emis'], H['glow']
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, NF - 1
CF = list(range(NF))
KF = list(range(0, NF + 2, 2))
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NF + 2)]


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def bake(idb, path, frames, vals, interp='CONSTANT'):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    vals = [tuple(v) if isinstance(v, (tuple, list, Vector, Euler)) else (v,) for v in vals]
    ii = {'CONSTANT': 'CONSTANT', 'LINEAR': 'LINEAR', 'BEZIER': 'BEZIER'}[interp]
    for i in range(len(vals[0])):
        fc = ad.action.fcurves.find(path, index=i) or ad.action.fcurves.new(path, index=i)
        kp = fc.keyframe_points
        n0 = len(kp)
        kp.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            p = kp[n0 + j]
            p.co = (f, float(v[i]))
            p.interpolation = ii
        fc.update()


def fxmat(name, strength, blend=True):
    """emission coloured by the object's colour; its alpha fades the object. Casts no shadow (Maine notes)"""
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


# ---------------------------------------------------------------- the sun: a real January sun (havana's day sun is in the north)
so = bpy.data.objects['sun']
if SHOT == 'arrival':
    az, el = 158.0, 41.0                                        # late morning, south-south-east
else:
    az, el = 118.0, 27.0                                        # morning, east-south-east
to_sun = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
so.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
so.data.energy = 5.0
so.data.color = (1.0, 0.94, 0.83) if SHOT == 'arrival' else (1.0, 0.9, 0.76)
WIND = Vector((-0.93, -0.36, 0))                                # the trade wind blows from the east-north-east

# ---------------------------------------------------------------- flags (images made in code; the 45-star flag from Ep 1)


def _img(name, w, h, fn):
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for j in range(h):
        v = (j + 0.5) / h
        for i in range(w):
            c = fn((i + 0.5) / w, v)
            k = (j * w + i) * 4
            px[k:k + 4] = (c[0], c[1], c[2], 1.0)
    img.pixels = px
    img.pack()
    return img


def _rgb(h):
    h = h.lstrip('#')
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


C_RED, C_YEL = _rgb('#b5342c'), _rgb('#e3b23c')


def spain_px(u, v):
    if 0.25 <= v <= 0.75:
        dx, dy = (u - 0.3) * 1.9, v - 0.5
        if (dx / 0.13) ** 2 + (dy / 0.15) ** 2 < 1.0:
            return C_RED if (dx / 0.1) ** 2 + (dy / 0.12) ** 2 < 1.0 else _rgb('#a8802a')
        return C_YEL
    return C_RED


def pennant_px(u, v):
    return _rgb('#27408a') if u < 0.18 else (_rgb('#efe9da') if v > 0.5 else _rgb('#b5342c'))


US_IMG = bpy.data.images.load(os.path.join(EP1, 'assets', 'us_flag_45.png'))
SPAIN_IMG = _img('spain_flag', 96, 64, spain_px)
PENN_IMG = _img('us_pennant_px', 64, 8, pennant_px)


def flag(name, img, L, Hh, loc, rot_z=0.0, wave=0.05, phase=0.0, parent=None, taper=0.0, speed=1.0, emit=0.3):
    """a flag on a subdivided plane (hoist at local x = 0, its top at the origin, flying toward +x), waving on twos"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=8, size=1)
    fl = bpy.context.active_object
    fl.name = name
    for v in fl.data.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5
        hh = Hh * (1 - taper * x)
        v.co = Vector((x * L, -Hh / 2 - (0.5 - y) * hh, 0.0))   # (a pennant tapers about its middle)
    fm = bpy.data.materials.new('flag_' + name)
    fm.use_nodes = True
    nt = fm.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Cubic'
    b = nt.nodes['Principled BSDF']
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    fm.use_backface_culling = False
    fl.data.materials.append(fm)
    wv = fl.modifiers.new('wave', 'WAVE')
    wv.use_x, wv.use_y = True, False
    wv.height, wv.width, wv.speed, wv.narrowness = wave * L, L * 0.38, 0.05 * L, 1.0
    wv.start_position_x = -0.3 * L
    if parent is not None:
        fl.parent = parent
    fl.location = loc
    fl.rotation_euler = (math.pi / 2, 0, rot_z)
    bake(fl, 'modifiers["wave"].time_offset', KF, [phase + TQ[f] * 30.0 * speed for f in KF])
    return fl


# ---------------------------------------------------------------- people (kit figures, swapped for sprite cards by the hook)
PGp = H['PG']
for k_, src_ in (('marine', 'sailor'), ('us_infantry98', 'sailor'), ('spanish98', 'sailor'), ('officer', 'officer'), ('dock0', 'sailor')):
    PGp['COSTUMES'].setdefault(k_, dict(PGp['COSTUMES'][src_]))
CP = {'__name__': 'card_poses'}
exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
LF = {'__name__': 'life'}
exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
LF['setup'](sc, FPS, NF, empty, ico, cyl, mesh_from)
NPEOPLE = [0]


def person(name, costume, loc, face_deg, parent=None, riding=False, cell=None, flip=None, breath=True, sway=0.0):
    """face_deg: the compass bearing the figure faces (0 = +y north, 90 = +x east)"""
    root, arm = PGp['person'](name, costume, (0, 0, 0), -face_deg)
    PGp['stand'](arm, 2, breathe=False)
    if parent is not None:
        root.parent = parent
    root.location = loc
    if riding:
        root['riding'] = True
    k = NPEOPLE[0]
    NPEOPLE[0] += 1
    rule = {}
    if breath:
        rule['breath'] = (0.006 + 0.003 * (k % 3), 3.4 + 0.45 * (k % 5), k * 1.37)
    if sway:
        rule['roll'] = (sway, 4.2 + 0.6 * (k % 4), k * 0.83)
    if cell:
        rule['cell'] = cell
        rule['flip'] = flip if flip is not None else 'face'
    POSE[name] = rule
    return root


def path_walker(name, costume, pts, t0, speed, seed, drift=0.06, z=None, hide_after=None):
    """a walker along a polyline (world xy or xyz), from t0 s at `speed` m/s with his own drifting pace
    (life.pace); stops at the end. hide_after: hidden once he has walked that far (into a doorway)"""
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else (z or 0.0))) for p in pts]
    seg = [(pts[i + 1] - pts[i]).to_2d().length for i in range(len(pts) - 1)]
    tot = sum(seg)
    PS, rt = LF['pace'](speed, seed, t0, drift=drift, pauses=0.0, nk=NF)
    d0 = pts[1] - pts[0]
    root = person(name, costume, pts[0], math.degrees(math.atan2(d0.x, d0.y)), breath=False)

    def at(s):
        s = min(s, tot)
        for i, L in enumerate(seg):
            if s <= L or i == len(seg) - 1:
                return pts[i].lerp(pts[i + 1], s / L if L > 1e-6 else 0.0)
            s -= L
    bake(root, 'location', CF, [at(PS[f]) for f in CF], 'LINEAR')
    root['walk_phase'] = random.Random(seed).uniform(0, 5)
    root['walk_rate'] = rt
    if hide_after is not None:
        hf = next((f for f in CF if PS[f] >= hide_after), None)
        if hf is not None:
            bake(root, 'hide_render', [0, hf], [0, 1])
            root.hide_render = False
    # face the last leg once he stops (the hook reads the root's facing when he stands)
    dl = pts[-1] - pts[-2]
    root.rotation_euler[2] = math.radians(-math.degrees(math.atan2(dl.x, dl.y))) + math.pi
    return root, PS


# ================================================================ ARRIVAL: the Maine steams in past the Morro
if SHOT == 'arrival':
    T_MID = (NF - 1) / 2 / FPS
    HEADING = math.atan2(CH_D.y, CH_D.x)

    def ship_at(t):
        return SHIP_MID + CH_D * SHIP_V * (t - T_MID)

    root = M['root']
    for n in [n for n in bpy.data.objects.keys() if n.startswith('chain') or n in ('buoy', 'buoy_top')]:
        bpy.data.objects[n].hide_render = True
    rr = random.Random(25)
    # a slow, stately motion: a little pitch and roll on the swell
    bake(root, 'location', CF, [ship_at(f / FPS) + Z * (0.05 * math.sin(f / FPS * 1.3)) for f in CF], 'LINEAR')
    bake(root, 'rotation_euler', CF, [(math.radians(0.35) * math.sin(f / FPS * 0.9 + 0.4), math.radians(0.2) * math.sin(f / FPS * 1.1), HEADING) for f in CF], 'LINEAR')
    L_, ZD, HD, fxs, hw = M['L'], M['ZD'], M['HD'], M['fx'], M['hw']
    aft = M['aft']
    # flags: the ensign at the stern staff, the courtesy flag of Spain at the fore truck, the pennant at the main
    ens_top = Vector((fxs(0.0) - 0.8, 0, HD + 6.2))
    flag('maine_ensign', US_IMG, 4.6, 2.42, ens_top + Vector((-0.06, 0, 0)), math.radians(228), wave=0.06, phase=2.0, parent=aft, speed=1.2)
    flag('maine_courtesy', SPAIN_IMG, 2.4, 1.6, Vector((fxs(0.645), 0, 36.3)), math.radians(226), wave=0.07, phase=7.0, parent=aft, speed=1.3)
    flag('maine_pennant', PENN_IMG, 6.0, 0.5, Vector((fxs(0.365), 0, 35.4)), math.radians(224), wave=0.09, phase=4.0, parent=aft, taper=0.85, speed=1.4)
    # the crew: seamen at the starboard rail (the side the camera sees), marines on the quarterdeck, officers on the bridge
    side = 1                                                    # port is local +y: the side the lens sees
    spots = [(0.84, None), (0.865, None), (0.89, None), (0.915, None), (0.94, None),          # the forecastle
             (0.38, -5.6), (0.45, -5.4), (0.53, -5.7), (0.6, -5.5),                         # the superstructure deck
             (0.15, None), (0.175, None)]                                                  # the quarterdeck
    for k, (f_, y_) in enumerate(spots):
        z_ = ZD if y_ is None else HD
        y = side * (hw(f_) - 0.75) if y_ is None else -side * y_
        person(f'crew_s{k}', 'sailor', Vector((fxs(f_), y, z_)), rr.uniform(-30, 30), parent=aft, riding=True, sway=0.6)
    for k2, f_ in enumerate((0.05, 0.08, 0.11)):
        person(f'crew_m{k2}', 'marine', Vector((fxs(f_), side * (hw(f_) - 1.6), ZD)), 0.0, parent=aft, riding=True)
    for k2, (f_, y_) in enumerate(((0.625, -5.8), (0.625, -3.6), (0.4, -4.2))):
        person(f'crew_o{k2}', 'officer', Vector((fxs(f_), -side * y_, HD + 2.4 if f_ > 0.5 else HD + 2.2)), 30.0, parent=aft, riding=True)
    person('crew_pilot', 'officer', Vector((fxs(0.625), 1.4 * side, HD + 2.4)), 300.0, parent=aft, riding=True)

    # the pilot launch: a small steam launch ahead and off the starboard bow, same speed, then easing off
    def launch(name, Lb=11.0, Bb=2.6, hull='#2f3640', house='#e9e4d6'):
        rb = empty(name, (0, 0, 0))
        rows = []
        for j in range(9):
            u = j / 8
            w = Bb / 2 * math.sin(math.pi * (0.06 + 0.84 * u)) ** 0.6
            xx = -Lb / 2 + Lb * u
            zz = 1.1 + 0.3 * max(0.0, u - 0.7) / 0.3
            rows.append([(xx, -w, zz), (xx, -w * 0.8, 0.2), (xx, 0, -0.5), (xx, w * 0.8, 0.2), (xx, w, zz)])
        verts = [v for r in rows for v in r]
        faces = [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(8) for i in range(4)]
        mesh_from(name + '_hull', verts, faces, hull, parent=rb)
        mesh_from(name + '_deck', [p for r in rows for p in (r[0], r[-1])], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(8)], '#9c8f73', parent=rb)
        box(name + '_house', -Lb * 0.25, -Bb * 0.3, 1.0, Lb * 0.12, Bb * 0.3, 2.6, house, parent=rb)
        box(name + '_roof', -Lb * 0.28, -Bb * 0.36, 2.6, Lb * 0.15, Bb * 0.36, 2.75, '#8a5a35', parent=rb)
        cyl(name + '_stack', (Lb * 0.02, 0, 2.7), (Lb * 0.0, 0, 4.6), 0.28, 0.28, '#2b2724', n=8, parent=rb)
        cyl(name + '_band', (Lb * 0.0, 0, 4.1), (Lb * 0.0, 0, 4.4), 0.3, 0.3, '#b5342c', n=8, parent=rb)
        cyl(name + '_staff', (-Lb * 0.48, 0, 1.0), (-Lb * 0.5, 0, 3.0), 0.03, 0.03, '#6b5a44', n=4, parent=rb)
        return rb
    PL = launch('pilot_launch')
    PL_OFF = -TO_SHIP * 0.42 - VR * 30.0                         # ahead of her, toward the lens and to its left
    pl_pts = []
    for f in CF:
        t = f / FPS
        p = ship_at(t) + PL_OFF + CH_D * (0.6 * (t - T_MID)) + CH_S * (0.9 * (t - T_MID))
        pl_pts.append(p + Z * (0.06 * math.sin(t * 2.1)))
    bake(PL, 'location', CF, pl_pts, 'LINEAR')
    bake(PL, 'rotation_euler', CF, [(math.radians(1.2) * math.sin(f / FPS * 2.3), math.radians(0.6) * math.sin(f / FPS * 1.7 + 1), HEADING + 0.12) for f in CF], 'LINEAR')
    flag('pilot_flag', SPAIN_IMG, 1.0, 0.66, Vector((-11.0 * 0.5, 0, 3.0)), math.radians(221), wave=0.08, phase=1.0, parent=PL, speed=1.6)
    person('pilot_hand0', 'officer', Vector((-1.0, 0.6, 1.0)), 120.0, parent=PL, riding=True, sway=0.8)
    person('pilot_hand1', 'dock0', Vector((3.2, -0.5, 1.0)), 60.0, parent=PL, riding=True, sway=1.0)
    person('pilot_hand2', 'sailor', Vector((-4.2, 0.0, 1.0)), 250.0, parent=PL, riding=True, sway=1.2)

    # harbor traffic: two rowed bumboats coming out to meet her, a lighter under sail going out
    def rowboat(name, Lb=6.0, Bb=1.8, hull='#5a4130', rowers=2, coxed=True):
        rb = empty(name, (0, 0, 0))
        rows = []
        for j in range(9):
            u = j / 8
            w = Bb / 2 * math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.7
            xx = -Lb / 2 + Lb * u
            zz = 0.75 + 0.25 * (abs(u - 0.5) * 2) ** 2
            rows.append([(xx, -w, zz), (xx, -w * 0.7, 0.15), (xx, 0, -0.2), (xx, w * 0.7, 0.15), (xx, w, zz)])
        verts = [v for r in rows for v in r]
        faces = [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(8) for i in range(4)]
        mesh_from(name + '_hull', verts, faces, hull, parent=rb)
        oars = []
        for q in range(rowers):
            x = -Lb * 0.12 + q * Lb * 0.22
            person(f'{name}_m{q}', 'sailor' if q % 2 == 0 else 'dock0', Vector((x, 0.0, 0.1)), 270.0, parent=rb, riding=True, cell='pa1', breath=False)
            for s in (-1, 1):
                pv = empty(f'{name}_oarpv{q}{s}', (x + 0.2, s * Bb * 0.48, 0.8), parent=rb)
                cyl(f'{name}_oar{q}{s}', (0, 0, 0), (0, s * 2.8, -0.75), 0.04, 0.04, '#6b5a44', n=4, parent=pv)
                oars.append((pv, s))
        if coxed:
            person(f'{name}_cox', 'dock0', Vector((Lb * 0.36, 0.0, 0.1)), 90.0, parent=rb, riding=True, sway=1.0)
        return rb, oars
    BOATS = []
    for k3, (p0, vel, ph) in enumerate(((CAMP.xy.to_3d() + TO_SHIP * 0.3 + VR * 26.0, -VR * 1.25, 0.0),
                                        (CAMP.xy.to_3d() + TO_SHIP * 0.52 + VR * 52.0, TO_SHIP.normalized() * 0.4 - VR * 1.0, 1.9))):
        rb, oars = rowboat(f'bumboat{k3}', hull=('#5a4130', '#e0dccd')[k3])
        yaw = math.atan2(vel.y, vel.x) + math.pi                # (the rowers face aft: the boat's local +x points astern)
        stroke = 1.7 + 0.2 * k3
        locs, rots = [], []
        for f in CF:
            t = f / FPS
            ph_ = 2 * math.pi * t / stroke + ph
            surge = 0.18 * math.sin(ph_)                         # the boat surges on each stroke
            locs.append(p0 + vel * t + vel.normalized() * surge + Z * (0.05 * math.sin(t * 2.6 + k3)))
            rots.append((math.radians(1.5) * math.sin(t * 2.0 + k3), math.radians(1.0) * math.sin(ph_), yaw))
        bake(rb, 'location', CF, locs, 'LINEAR')
        bake(rb, 'rotation_euler', CF, rots, 'LINEAR')
        for pv, s in oars:                                       # the oars sweep and dip
            bake(pv, 'rotation_euler', CF, [(s * math.radians(14) * (0.5 + 0.5 * math.cos(2 * math.pi * (f / FPS) / stroke + ph)),
                                             0.0, s * math.radians(32) * math.sin(2 * math.pi * (f / FPS) / stroke + ph)) for f in CF], 'LINEAR')
        BOATS.append(rb)

    def lighter_sail(name, loc, yaw, vel):
        rb = empty(name, (0, 0, 0))
        box(name + '_hull', -6, -1.6, -0.5, 6, 1.6, 1.1, '#4a4038', parent=rb)
        box(name + '_load', -3.5, -1.2, 1.1, 2.5, 1.2, 1.8, '#cbb98c', parent=rb)
        cyl(name + '_mast', (1.5, 0, 1.1), (1.5, 0, 11.0), 0.12, 0.08, '#6b5a44', n=5, parent=rb)
        mesh_from(name + '_sail', [(1.6, 0.2, 1.8), (1.6, 0.2, 10.8), (-4.5, 1.6, 2.2)], [(0, 1, 2)], '#ece3cc', parent=rb)
        mesh_from(name + '_jib', [(1.5, 0.1, 10.0), (6.0, 0.4, 1.4), (1.6, 0.6, 1.6)], [(0, 1, 2)], '#e2d8bd', parent=rb)
        person(name + '_helm', 'dock0', Vector((-5.0, 0.0, 1.1)), 90.0, parent=rb, riding=True, sway=1.0)
        bake(rb, 'location', CF, [loc + vel * (f / FPS) + Z * 0.05 * math.sin(f / FPS * 1.8) for f in CF], 'LINEAR')
        bake(rb, 'rotation_euler', CF, [(math.radians(5.0 + 1.2 * math.sin(f / FPS * 1.4)), 0, yaw) for f in CF], 'LINEAR')
        return rb
    lighter_sail('lighter_sail', SHIP_MID + TO_SHIP * 0.6 + VR * 120.0, math.atan2(-VR.y, -VR.x), -VR * 1.8)
    # the Morro's flag: Spain's, on a staff on the castle
    MX, MY = H['MX'], H['MY']
    cyl('morro_flagstaff', (MX + 60, MY - 10, 34), (MX + 60, MY - 10, 52), 0.25, 0.15, '#6b5a44', n=6)
    flag('morro_flag', SPAIN_IMG, 9.0, 6.0, Vector((MX + 60, MY - 10, 51.8)), math.radians(200), wave=0.05, phase=5.0, speed=0.9)

# ================================================================ MORRO: the upper battery, 1 January 1899
if SHOT == 'morro':
    # havana's two small upper blocks would stand in the middle of the battery: gone (the big block is its body)
    for n in ('morro_wall1', 'morro_wall2'):
        bpy.data.objects[n].hide_render = True
    STONE, STONE_DK, PAVE, PAVE_DK = '#d8cbad', '#b3a587', '#cdbf9e', '#b9ab8b'
    IRON = '#2f2e2b'
    box('bat_pave', *LM(-75, -5, -0.4), *LM(75, 86, 0.0), PAVE)
    for k in range(-7, 8):                                       # stone courses in the paving (they read the perspective)
        box(f'bat_joint_x{k}', *LM(k * 10 - 0.08, -5, 0.0), *LM(k * 10 + 0.08, 86, 0.02), PAVE_DK)
    for k in range(0, 9):
        box(f'bat_joint_y{k}', *LM(-75, k * 10 - 0.08, 0.0), *LM(75, k * 10 + 0.08, 0.02), PAVE_DK)
    # the harbor-side parapet: merlons and low embrasures, a cordon; the west parapet the same
    x = -75.0
    k = 0
    while x < 75:
        w = 6.0
        box(f'par_s{k}', *LM(x, -5.0, 0.0), *LM(x + w, -3.6, 1.05), STONE)
        box(f'par_s{k}c', *LM(x - 0.05, -5.1, 1.05), *LM(x + w + 0.05, -3.5, 1.22), STONE_DK)
        box(f'par_e{k}', *LM(x + w, -5.0, 0.0), *LM(x + w + 1.4, -3.6, 0.45), STONE_DK)    # embrasure sill
        x += w + 1.4
        k += 1
    for k in range(12):
        y0 = -3.6 + k * 7.4
        box(f'par_w{k}', *LM(-75, y0, 0.0), *LM(-73.6, y0 + 6.0, 1.05), STONE)
        box(f'par_w{k}c', *LM(-75.1, y0 - 0.05, 1.05), *LM(-73.5, y0 + 6.05, 1.22), STONE_DK)

    def garita(name, x, y):
        cyl(name, LM(x, y, 0.0), LM(x, y, 3.0), 1.35, 1.25, STONE, n=14)
        cyl(name + '_band', LM(x, y, 3.0), LM(x, y, 3.25), 1.42, 1.42, STONE_DK, n=14)
        ob = ico(name + '_dome', tuple(LM(x, y, 3.25)), 1.0, STONE, 2, (1.3, 1.3, 1.25), seed=7)
        cyl(name + '_knob', LM(x, y, 4.4), LM(x, y, 4.9), 0.18, 0.1, STONE_DK, n=8)
        box(name + '_slit', *LM(x - 0.12, y - 1.4, 1.6), *LM(x + 0.12, y - 1.1, 2.3), '#3a3934')
        box(name + '_door', *LM(x - 0.4, y + 1.0, 0.0), *LM(x + 0.4, y + 1.35, 2.0), '#3a3934')
    garita('garita_sw', -73.0, -3.0)
    garita('garita_se', 73.0, -3.0)
    garita('garita_w', -74.0, 44.0)
    # old guns on their carriages at the embrasures
    for k, xg in enumerate((-46.8, -32.6, 25.4, 39.6)):
        box(f'gun{k}_car', *LM(xg - 0.6, -2.0, 0.0), *LM(xg + 0.6, 0.4, 0.7), '#5a4636')
        for s in (-1, 1):
            cyl(f'gun{k}_wh{s}', LM(xg + s * 0.66, -1.3, 0.38), LM(xg + s * 0.78, -1.3, 0.38), 0.38, 0.38, '#3b2f27', n=10)
        cyl(f'gun{k}_tube', LM(xg, 0.6, 0.95), LM(xg, -4.6, 0.95), 0.32, 0.22, IRON, n=10)
    # the gate: a guard-house block on the west side with an arched passage down to the lower works
    GX = -26.0                                                     # the arch's centre (local x); the front faces north
    box('gate_block', *LM(GX - 7.5, 4.0, 0.0), *LM(GX + 7.5, 12.5, 5.2), STONE)
    box('gate_cornice', *LM(GX - 7.8, 3.7, 5.2), *LM(GX + 7.8, 12.8, 5.6), STONE_DK)
    box('gate_par', *LM(GX - 7.8, 3.7, 5.6), *LM(GX + 7.8, 12.8, 6.3), STONE)
    box('gate_arch', *LM(GX - 1.6, 12.45, 0.0), *LM(GX + 1.6, 12.62, 3.0), '#2b2a27')
    cyl('gate_archtop', LM(GX, 12.45, 3.0), LM(GX, 12.62, 3.0), 1.6, 1.6, '#2b2a27', n=12)
    box('gate_lintel', *LM(GX - 2.3, 12.5, 4.5), *LM(GX + 2.3, 12.7, 4.75), STONE_DK)
    for k, xw in enumerate((GX - 5.0, GX + 5.0)):
        box(f'gate_win{k}', *LM(xw - 0.5, 12.5, 2.2), *LM(xw + 0.5, 12.62, 3.6), '#3a3934')
    # the flagstaff: a tall mast on a stone plinth, a truck at the top, the halyard
    FS = LM(-8.0, 12.0)
    POLE_H = 15.0
    box('fs_plinth', *(FS + Vector((-1.1, -1.1, 0.0))), *(FS + Vector((1.1, 1.1, 0.55))), STONE_DK)
    box('fs_plinth2', *(FS + Vector((-0.7, -0.7, 0.55))), *(FS + Vector((0.7, 0.7, 0.9))), STONE)
    cyl('fs_pole', FS + Vector((0, 0, 0.9)), FS + Vector((0, 0, POLE_H)), 0.17, 0.09, '#e9e2cf', n=10)
    ico('fs_truck', tuple(FS + Vector((0, 0, POLE_H + 0.12))), 0.22, '#c9a648', 1)
    cyl('fs_halyard', FS + Vector((0.14, -0.06, 1.3)), FS + Vector((0.13, -0.06, POLE_H - 0.1)), 0.016, 0.016, '#d8d0bc', n=3)
    cyl('fs_cleat', FS + Vector((0.18, -0.08, 1.2)), FS + Vector((0.18, -0.08, 1.45)), 0.04, 0.04, IRON, n=4)
    FL_L, FL_H = 6.2, 3.27
    FTOP = FS.z + POLE_H - 0.25
    FROT = math.radians(205)                                      # flying west-south-west, broadside to the lens
    us_flag = flag('us_flag', US_IMG, FL_L, FL_H, FS + Vector((0.12, -0.04, 0)), FROT, wave=0.05, phase=3.0, speed=1.0)
    sp_flag = flag('spain_flag', SPAIN_IMG, FL_L * 0.92, FL_H * 0.92 * 1.0, FS + Vector((0.12, -0.04, 0)), FROT, wave=0.05, phase=11.0, speed=1.0)
    # (clip t) 0 - 3.7 Spain's flag flies; 3.7 - 5.7 hauled down; 6.0 the American flag bent on; 6.1 - 8.5 it goes up
    Z_LOW = FS.z + 1.9
    sp_z, us_z, sp_sx, us_sx, sp_h, us_h = [], [], [], [], [], []
    for f in CF:
        t = f / FPS
        sp_z.append(FTOP + (Z_LOW - FTOP) * smoother((t - 3.7) / 2.0))
        us_z.append(Z_LOW + (FTOP - Z_LOW) * smoother((t - 6.1) / 2.4))
        sp_sx.append(1.0 - 0.8 * smoother((t - 4.9) / 0.9))      # gathered in as it comes into his hands
        us_sx.append(0.2 + 0.8 * smoother((t - 6.15) / 1.2))     # shaken out as it climbs into the wind
        sp_h.append(1 if t > 5.85 else 0)
        us_h.append(1 if t < 5.9 else 0)
    bake(sp_flag, 'location', CF, [Vector((sp_flag.location.x, sp_flag.location.y, z)) for z in sp_z], 'LINEAR')
    bake(us_flag, 'location', CF, [Vector((us_flag.location.x, us_flag.location.y, z)) for z in us_z], 'LINEAR')
    bake(sp_flag, 'scale', CF, [(s, 1, 1) for s in sp_sx], 'LINEAR')
    bake(us_flag, 'scale', CF, [(s, s ** 0.3, 1) for s in us_sx], 'LINEAR')
    bake(sp_flag, 'hide_render', CF, sp_h)
    bake(us_flag, 'hide_render', CF, us_h)

    # ---- the people. US infantry in two ranks on the east side of the battery, square to the flagstaff (in profile to
    # the lens, facing image-right), their officer in front; a colour sergeant at the halyard for the raising
    US_LINE = []
    rr = random.Random(1899)
    LA, LB = Vector((10.0, 30.0)), Vector((1.5, 10.5))
    ld = (LB - LA).normalized()
    nrm = Vector((-ld.y, ld.x))
    if nrm.dot(Vector((FS.x - MO.x, FS.y - MO.y)) - LA) < 0:
        nrm = -nrm                                                  # (the front: toward the staff)
    for rank in range(2):
        for i in range(16):
            q = LA + ld * (i * 1.3 + (0.65 if rank else 0.0) + rr.uniform(-0.05, 0.05)) - nrm * (1.45 * rank)
            nm = f'us_r{rank}_{i}'
            person(nm, 'us_infantry98', LM(q.x, q.y), math.degrees(math.atan2(nrm.x, nrm.y)) + rr.uniform(-3, 3))
            US_LINE.append(nm)
    oc = (LA + LB) / 2 + nrm * 3.2
    person('us_officer', 'us_infantry98', LM(oc.x, oc.y), math.degrees(math.atan2(nrm.x, nrm.y)))
    person('us_halyard', 'us_infantry98', FS + Vector((1.0, 0.9, 0.0)), 225.0)
    # present arms on the raising (c_us_inf pa1: the rifle brought up in front), the whole line together
    for nm in US_LINE + ['us_officer']:
        POSE[nm].setdefault('beats', []).append((int(6.15 * FPS), int(9.7 * FPS), dict(cell='pa1', pose_at=None, flip='face')))
    # the Spanish detachment: eight men in two files west of the staff, facing it; at the hauling down they face about
    # and march off through the gate (hidden once inside the arch)
    GATE_IN = LM(GX, 11.6)
    # (Nov 28 first pass: two files converging on the arch bunched up and were still outside at the end.) Now one rank
    # of six strung out along the route: at 5.2 s, once the flag is down, they face right and file off, the rank becoming
    # the column, round the corner and in through the arch (profile walk, then the back walk), each hidden at the arch
    for i in range(6):
        p = LM(-21.0 + i * 1.35 + rr.uniform(-0.06, 0.06), 18.6 + rr.uniform(-0.06, 0.06))
        pts = [p, LM(-23.6, 18.2), LM(GX + 0.2, 15.6), GATE_IN]
        L0 = sum((pts[j + 1] - pts[j]).to_2d().length for j in range(3))
        r_, PS = path_walker(f'sp_{i}', 'spanish98', pts, 5.2 + rr.uniform(0.0, 0.12), 1.3, 300 + i, drift=0.025, hide_after=L0 - 0.95)
        r_.rotation_euler[2] = math.radians(-100.0) + math.pi        # (standing: facing east-south-east, to the staff)
    # their sergeant hauls the flag down, gathers it in and follows them out
    pts = [FS + Vector((-1.0, 0.9, 0.0)), LM(-15.0, 16.6), LM(-23.6, 16.4), LM(GX + 0.2, 15.0), GATE_IN]
    L0 = sum((pts[j + 1] - pts[j]).to_2d().length for j in range(4))
    r_, _ = path_walker('sp_sgt', 'spanish98', pts, 6.6, 1.25, 377, hide_after=L0 - 0.95)
    r_.rotation_euler[2] = math.radians(-135.0) + math.pi
    # their officer, standing by the gate, goes in last
    pts = [LM(GX + 4.0, 15.2), LM(GX - 0.2, 14.6), GATE_IN]
    path_walker('sp_off', 'spanish98', pts, 13.6, 1.0, 388, hide_after=(pts[1] - pts[0]).to_2d().length + (pts[2] - pts[1]).to_2d().length - 0.95)
    # US soldiers about the battery: one walking up behind the line early, one crossing behind the staff, two coming
    # up from the gate when it is clear
    path_walker('us_walk0', 'us_infantry98', [LM(19.0, 6.0), LM(18.0, 33.0)], 0.0, 1.15, 501)
    path_walker('us_walk2', 'us_infantry98', [LM(2.0, 3.0), LM(-16.0, 5.5)], 9.5, 1.1, 503)
    path_walker('us_walk1', 'us_infantry98', [GATE_IN, LM(GX + 1.0, 14.5), LM(-14.0, 22.0)], 16.0, 1.2, 502)
    # life: gulls over the battery and the harbor
    for k in range(7):
        rk = random.Random(70 + k)
        c = LM(rk.uniform(-40, 30), rk.uniform(-60, 10), rk.uniform(14, 34))
        LF['wheel'](f'gull{k}', c, rk.uniform(8, 22), rk.uniform(7, 12) * (1 if k % 2 else -1), rk.uniform(0, 6.28),
                    col='#f2efe6', span=rk.uniform(0.8, 1.1), bank=-18.0 if k % 2 else 18.0, flap=0.5)
    # a steam launch crossing the inner harbor below, and a schooner standing out of the channel
    LCH = empty('far_launch', (0, 0, 0))
    box('far_launch_h', -6, -1.3, -0.3, 6, 1.3, 1.2, '#e9e4d6', parent=LCH)
    cyl('far_launch_s', (0, 0, 1.2), (0, 0, 3.6), 0.3, 0.3, '#2b2724', n=6, parent=LCH)
    bake(LCH, 'location', CF, [Vector((-760.0 + 2.5 * f / FPS, 1180.0 - 1.6 * f / FPS, 0)) for f in CF], 'LINEAR')
    LCH.rotation_euler[2] = math.atan2(-1.6, 2.5)

# ================================================================ the finishing pass (havana's own)
exec(compile(part2, H['__file__'], 'exec'), H)
sys.argv = saved_argv

# ================================================================ effects (made after the pass so it leaves them alone)
FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
M_FOAM = fxmat('fx_foam', 1.0)
M_SMOKE = FX['soft_mat']('fx_smoke', '#ece6da', '#8c8f94', lo=0.05, hi=1.4, feather=0.55, rim=0.08, shadows=False)
M_SMOKE_DK = FX['soft_mat']('fx_smoke_dk', '#bdb6aa', '#55585e', lo=0.05, hi=1.4, feather=0.55, rim=0.06, shadows=False)


def puffs(name, src_fn, m, n, life, r0, r1, rise, drift, seed, frames=CF):
    """smoke from a moving stack: each puff is born at the stack where it was at its birth (src_fn(t) -> world point),
    swells, rises and drifts downwind (world), thins out. Continuous in time (no stepping, no pops)"""
    rr = random.Random(seed)
    bm0 = []
    for k in range(n):
        bm = bmesh.new()
        FX['_ball'](bm, (0, 0, 0), 1.0, (1.0, 1.0, 0.9), rr, 2)
        for j in range(2):
            a = rr.uniform(0, 2 * math.pi)
            FX['_ball'](bm, (0.55 * math.cos(a), 0.55 * math.sin(a), rr.uniform(-0.2, 0.35)), rr.uniform(0.55, 0.75), (1, 1, 0.9), rr, 2)
        ob = FX['_obj'](f'{name}{k}', bm, m)
        ob.visible_shadow = False
        ph, wob, sz = k / n + rr.uniform(-0.25, 0.25) / n, rr.uniform(0, 6.28), rr.uniform(0.75, 1.25)
        L_, S_, C_ = [], [], []
        for f in frames:
            t = f / FPS
            a = (t / life + ph) % 1.0
            tb = t - a * life
            pos = src_fn(tb) + Z * rise * (1 - (1 - a) ** 1.6) + drift * (a * life) + \
                Vector((math.sin(t * 0.7 + wob), math.cos(t * 0.5 + wob), 0)) * 0.2 * r1 * a
            r = (r0 + (r1 - r0) * a ** 0.8) * sz
            fade = min(1.0, a / 0.05) * (1 - max(0.0, (a - 0.5) / 0.5)) ** 1.5
            L_.append(pos); S_.append((r, r, r * 0.9)); C_.append((1, 1, 1, fade * 0.85))
        # a puff wraps from the end of its life to its birth: hide it on that one frame step so it never jumps
        bake(ob, 'location', frames, L_, 'LINEAR')
        bake(ob, 'scale', frames, S_, 'LINEAR')
        bake(ob, 'color', frames, C_, 'LINEAR')
        bm0.append(ob)
    return bm0


if SHOT == 'arrival':
    MWf = lambda t: (Matrix.Translation(ship_at(t)) @ Euler((0, 0, HEADING)).to_matrix().to_4x4())
    for k, f_ in enumerate((0.47, 0.555)):
        top = Vector((fxs(f_), 0, HD + 16.4))
        puffs(f'maine_smoke{k}', lambda t, top=top: MWf(t) @ top, M_SMOKE_DK if k else M_SMOKE, 14, 6.5, 1.1, 6.5, 9.0, WIND * 3.2, 40 + k)
    puffs('launch_smoke', lambda t: ship_at(t) + PL_OFF + CH_D * (0.6 * (t - T_MID)) + CH_S * (0.9 * (t - T_MID)) + Z * 4.7,
          M_SMOKE_DK, 10, 3.5, 0.3, 2.2, 3.5, WIND * 2.5, 55)
    # foam: the bow wave and the wash along her side (riding with her), a wake laid on the water astern
    bw = []
    for s in (-1, 1):
        for j in range(5):
            x0 = fxs(0.995) - j * 2.2
            y0 = s * (hw(min(0.99, 0.995 - j * 0.022)) + 0.1)
            bw.append([(x0, y0 + s * 0.1, 0.25), (x0 - 10.0 - j * 3, y0 + s * (2.6 + j * 0.9), 0.22), (x0 - 7.0 - j * 3, y0 + s * (1.0 + j * 0.3), 0.24)])
    for s in (-1, 1):
        for j in range(9):
            f_ = 0.9 - j * 0.09
            x0 = fxs(f_)
            bw.append([(x0, s * (hw(f_) + 0.05), 0.24), (x0 - 7.0, s * (hw(f_) + 0.9), 0.22), (x0 - 4.0, s * (hw(f_) + 0.25), 0.24)])
    ob = mesh_from('bow_foam', [tuple(p) for tri in bw for p in tri], [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(len(bw))], '#ffffff', parent=M['root'])
    setmat(ob, M_FOAM)
    ob.color = rgba('#e9efe9', 0.9, 0.8)
    rw = random.Random(8)
    NW, WL = 30, 16.0                                           # patches, and the seconds each lives on the water
    stern = lambda t: ship_at(t) + CH_D * (fxs(0.0) - 1.5)
    for k in range(NW):
        ob = mesh_from(f'wake{k}', [(0, -1.0, 0), (5.0, 0, 0), (0, 1.0, 0), (-4.0, 0.2, 0)], [(0, 1, 2, 3)], '#ffffff')
        setmat(ob, M_FOAM)
        side = 1 if k % 2 else -1
        jit = rw.uniform(-0.5, 0.5)
        ph = (k // 2) / (NW / 2) + rw.uniform(-0.01, 0.01)
        L_, S_, C_ = [], [], []
        for f in CF:
            t = f / FPS
            a = (t / WL + ph) % 1.0                              # its age as a fraction of its life
            tb = t - a * WL                                      # laid at the stern then; stays put on the water
            pos = stern(tb) + CH_S * side * (1.0 + 7.0 * a ** 0.7 + jit) + Z * 0.22
            L_.append(pos)
            S_.append((1.0 + 2.2 * a, 0.7 + 0.8 * a, 1))
            C_.append(rgba('#e9efe9', 0.9, 0.7 * min(1.0, a / 0.04) * (1 - a) ** 1.4))
        bake(ob, 'location', CF, L_, 'LINEAR')
        bake(ob, 'scale', CF, S_, 'LINEAR')
        bake(ob, 'color', CF, C_, 'LINEAR')
        ob.rotation_euler[2] = HEADING + side * 0.2 + jit * 0.1
    # gulls following her in, and wheeling over the channel
    for k in range(9):
        rk = random.Random(90 + k)
        base = SHIP_MID + CH_D * rk.uniform(-60, 140) + CH_S * rk.uniform(-30, 90)
        piv = LF['wheel'](f'gull{k}', base + Z * rk.uniform(14, 34), rk.uniform(10, 26), rk.uniform(7, 12) * (1 if k % 2 else -1), rk.uniform(0, 6.28),
                          col='#f4f1e8', span=rk.uniform(1.0, 1.3), bank=-18.0 if k % 2 else 18.0, flap=0.5)
        bake(piv, 'location', CF, [piv.location + CH_D * SHIP_V * 0.8 * (f / FPS - T_MID) for f in CF], 'LINEAR')
    # a shimmer on the water: pale slivers lying across the view, each slowly brightening and fading (no blinking)
    M_GLINT = fxmat('fx_glint', 1.15)
    rg = random.Random(31)
    fwd = TO_SHIP.normalized()
    for k in range(170):
        d = 25.0 + 420.0 * rg.random() ** 1.6
        q = CAMP.xy.to_3d() + fwd * d + VR * rg.uniform(-0.62, 0.62) * d
        q.z = 0.3
        Lg, wg = rg.uniform(0.025, 0.06) * (d * 0.5 + 6), rg.uniform(0.004, 0.009) * (d * 0.5 + 6)
        ob = mesh_from(f'shim{k}', [tuple(q - VR * Lg / 2), tuple(q + VR * Lg / 2 + fwd * wg * 0.2), tuple(q + VR * Lg * 0.1 + fwd * wg)], [(0, 1, 2)], '#ffffff')
        setmat(ob, M_GLINT)
        per, ph = rg.uniform(2.5, 5.5), rg.uniform(0, 6.28)
        bake(ob, 'color', KF, [rgba('#eef0e4', 1.0, 0.55 * max(0.0, math.sin(2 * math.pi * (f / FPS) / per + ph)) ** 2) for f in KF], 'LINEAR')
    # fair-weather cumulus over the mouth and the sea beyond, drifting west on the trade wind
    CMx = bpy.data.materials.get('cloud')
    for k, (dist, side, cz, cw) in enumerate(((2600, -0.35, 520, 300), (3400, 0.25, 640, 380), (4200, -0.05, 760, 460), (3000, 0.6, 560, 260))):
        c_ = CAMP + fwd * dist + VR * side * dist
        for ob in FX['bank'](f'acl{k}', (c_.x, c_.y, cz), cw * 2.0, CMx, seed=80 + k, n=3, height=cw * 0.45):
            bake(ob, 'location', [0, NF - 1], [ob.location.copy(), ob.location + WIND * 5.0 * (NF / FPS)], 'LINEAR')
    # the water near the eye: havana's fine facets moved here
    near = bpy.data.objects['water_near']
    near.location = (CAMP + TO_SHIP * 0.6).to_tuple()
    near.location.z = 0.03

if SHOT == 'morro':
    puffs('launch_smoke', lambda t: Vector((-760.0 + 2.5 * t, 1180.0 - 1.6 * t, 3.8)), M_SMOKE_DK, 8, 3.5, 0.3, 2.5, 4.0, WIND * 2.5, 56)
    # clouds drifting slowly over the sky behind the flag
    CMx = bpy.data.materials.get('cloud')
    for k, (cx, cy, cz, cw) in enumerate(((-1600, -900, 520, 360), (-400, -1500, 640, 420), (-2400, 300, 600, 300))):
        obs = FX['bank'](f'mcl{k}', (cx, cy, cz), cw * 2.0, CMx, seed=60 + k, n=3, height=cw * 0.42)
        for ob in obs:
            bake(ob, 'location', [0, NF - 1], [ob.location.copy(), ob.location + WIND * 4.0 * (NF / FPS)], 'LINEAR')

# ---- the water's heave: continuous and slow (Maine notes); a little less glossy so the facets don't blink
drift = bpy.data.objects['water_drift']
drift.animation_data_clear()
bake(drift, 'location', CF, [(0.3 * f / FPS, 0.12 * f / FPS, 0.6 * f / FPS) for f in CF], 'LINEAR')
swell_tex = bpy.data.textures['swell']
swell_tex.noise_scale, swell_tex.noise_depth = 40.0, 0
bpy.data.objects['water_near'].modifiers['swell'].strength = 0.45
wb_ = mat(H['WATER']).node_tree.nodes.get('Principled BSDF')
wb_.inputs['Roughness'].default_value = 0.18

# ================================================================ the camera: an eased, stately move
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
(p0, l0, n0), (p1, l1, n1) = CAM0
cl, tl, ll = [], [], []
for f in CF:
    u = f / max(1, NF - 1)
    k = (0.5 - 0.5 * math.cos(math.pi * (0.06 + 0.88 * u)) - 0.0089) / 0.9822
    cl.append(p0.lerp(p1, k)); tl.append(l0.lerp(l1, k)); ll.append(n0 + (n1 - n0) * k)
if SHOT == 'arrival':                                           # (the aim follows her a little as she comes on)
    tl = [l + CH_D * SHIP_V * (f / FPS - (NF - 1) / 2 / FPS) * 0.35 for f, l in zip(CF, tl)]
bake(cam, 'location', CF, cl, 'LINEAR')
bake(tgt, 'location', CF, tl, 'LINEAR')
bake(cam.data, 'lens', CF, ll, 'LINEAR')
cam.data.clip_start = 0.3
if os.environ.get('TOP'):
    cam.animation_data_clear(); tgt.animation_data_clear(); cam.data.animation_data_clear()
    c_ = (SHIP_MID if SHOT == 'arrival' else MO)
    cam.location = c_ + Vector((0, 1, 1500 if SHOT == 'arrival' else 260))
    tgt.location = c_
    cam.data.lens = 24

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CX_)
if CARDS:
    CX_['install']()
CP['install']()
HG = CP['_hook']()
if HG:
    _orig_upd = HG['_update']

    def _upd(frame):
        _orig_upd(frame)
        for c in HG['_state']['cards']:
            for n in c['card'].data.materials[0].node_tree.nodes:
                if n.type == 'EMISSION':
                    n.inputs['Strength'].default_value = 0.12        # (day: just enough to lift the shade side)
    HG['_update'] = _upd
ee = sc.eevee
ee.ssr_quality, ee.use_ssr_halfres = 1.0, False
ee.bloom_intensity = 0.03
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
sc.render.resolution_percentage = SCALE
print('HAVANA_EP2 built:', SHOT, 'objects', len(bpy.data.objects), flush=True)
FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else list(range(0, NF, int(os.environ.get('STEP', '1'))))
stills = bool(os.environ.get('STILLS'))
sub = os.path.join(OUT, '_stills' if stills else SHOT)
os.makedirs(sub, exist_ok=True)
for lf in FR:
    path = os.path.join(sub, f'{SHOT}_{lf:04d}' + ('_top' if os.environ.get('TOP') else '') + '.png' if stills else f'{lf:04d}.png')
    if not stills and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(lf)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', SHOT, lf, round(time.time() - t, 2), flush=True)
