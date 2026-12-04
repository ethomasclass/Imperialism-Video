# Ep 3 ch67, round 5: the Senate rebuilt (Ellis, Dec 2: "a little boring in terms of shot and the paper falling is not
# super effective in terms of drama"; new ending: the tally and the gavel). exec'd by ch67.py inside the Senate branch
# (module globals: the room, DESKS, the card helpers, BT, CUSTOM / FOCUS / FSTOP). SEN5=0 brings back rounds 2-4.
#   s1   before the vote (ch06 86.40-95.90): a slow dolly at seated-head height behind a row of senators, desks and an
#        inkstand soft in front, a speaker on his feet beyond, the chamber in haze
#   s3   the roll call (clip frames 0-163): low along the desks, senators rise in turn to vote, big in frame
#   s4a  the tally (frames 164-226): the clerk's sheet under the lamp, YEAS / NAYS; the pen writes 57, then 27
#   s4b  the gavel (frames 227-304): it comes down on "needed" (frame 270), black from frame 276
# s3 / s4a / s4b are one 305-frame clip (ch67_s3_r4.mp4): each CAM renders its own frame range into the same folder.
import os, math, random
from mathutils import Vector, Matrix

C_ = ED['c']
SEG = {'s3': (0, F_(C_('s3', 5.85))), 's4a': (F_(C_('s3', 5.85)), F_(C_('s3', 8.46))), 's4b': (F_(C_('s3', 8.46)), N)}
STRIKE = F_(C_('s3', 10.26))                 # the onset of "needed": the gavel lands on this frame
BLACK_F = STRIKE + 6
print('R5 segments', SEG, 'strike frame', STRIKE, 'black from', BLACK_F, flush=True)


def envv(key, d):
    e = os.environ.get(key)
    return Vector([float(v) for v in e.split(',')]) if e else Vector(d)


def basis(cp, ap):
    f = (ap - cp).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    return f, r, r.cross(f)


def proj(p, cp, ap, lens):
    """(x, y, depth): x, y as fractions of the frame WIDTH from the centre (the frame is +-0.5 by +-0.28)"""
    f, r, u = basis(cp, ap)
    d = Vector(p) - cp
    z = d.dot(f)
    if z <= 1e-3:
        return None
    k = lens / 36.0
    return d.dot(r) / z * k, d.dot(u) / z * k, z


def glide(x):
    """0..1 never stopping: half linear, half smoothstep (starts and ends at half speed)"""
    x = min(1.0, max(0.0, x))
    return 0.5 * x + 0.5 * x * x * (3 - 2 * x)


def path_keys(keys, f):
    """keys [(t, pos, aim)], glide between consecutive keys"""
    t = f / FPS
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (ta, pa, aa), (tb, pb, ab) in zip(keys, keys[1:]):
        if t <= tb:
            u = glide((t - ta) / (tb - ta))
            return pa.lerp(pb, u), aa.lerp(ab, u)
    (ta, pa, aa), (tb, pb, ab) = keys[-2], keys[-1]
    u = (t - ta) / (tb - ta)                      # past the last key: keep drifting at the end speed
    return pa.lerp(pb, u), aa.lerp(ab, u)


def hide_desk(root, chair_only=False):
    for ch in root.children:
        if chair_only and not any(ch.name.endswith(s) for s in ('seat', 'cbase', 'cback', 'carm-1', 'carm1')):
            continue
        ch.hide_render = True
        ch.hide_viewport = True


def dress_desk(mb, root, x, y, z, ar, seed, ink=True):
    """an inkstand (glass well, brass collar), a dip pen on its rest, papers, a closed journal on a desk lid"""
    rr = random.Random(seed)
    R_ = Matrix.Rotation(ar, 3, 'Z')
    P = lambda lx, ly, lz: Vector((x, y, z)) + R_ @ Vector((lx, ly, lz))
    deg = math.degrees(ar)
    zt = 0.745
    if ink:
        c = P(0.2, 0.05, zt)
        mb.obox(c + Vector((0, 0, 0.006)), (0.075, 0.05, 0.006), deg, '#3a2a1c')                 # the stand tray
        mb.obox(c + Vector((0.025, 0, 0.034)), (0.022, 0.022, 0.022), deg + 45, '#283236')        # the glass well
        mb.cyl(c + Vector((0.025, 0, 0.056)), c + Vector((0.025, 0, 0.064)), 0.016, 0.014, '#b08a3e', n=10)
        mb.cyl(c + Vector((0.025, 0, 0.0645)), c + Vector((0.025, 0, 0.066)), 0.012, 0.012, '#0c0a0a', n=10)  # the ink
        mb.obox(c + Vector((-0.035, 0, 0.022)), (0.012, 0.012, 0.016), deg, '#b08a3e')              # the sand pot
        p0, p1 = P(0.05, -0.08, zt + 0.014), P(0.21, -0.03, zt + 0.02)                            # the dip pen
        mb.cyl(p0, p1, 0.004, 0.0035, '#1c1414', n=6)
        mb.cyl(p1, p1 + (p1 - p0).normalized() * 0.025, 0.0028, 0.0006, '#8a8a86', n=5)
    for k in range(rr.randint(1, 3)):
        mb.obox(P(rr.uniform(-0.22, 0.0), rr.uniform(-0.12, 0.08), zt + 0.002 + 0.0015 * k), (0.105, 0.075, 0.0012),
                deg + rr.uniform(-14, 14), rr.choice(('#ece6d6', '#e4dccb', '#f0ead8')))
    if rr.random() < 0.6:
        mb.obox(P(rr.uniform(-0.25, -0.1), rr.uniform(0.05, 0.14), zt + 0.016), (0.09, 0.06, 0.014), deg + rr.uniform(-10, 10),
                rr.choice(('#5a2a22', '#2e3a4a', '#3a3226')))


SEN_SIT = [('fh_gent_d', 22), ('fh_gent_e', 20), ('fh_gent_h', 22), ('fh_gent_j', 16), ('nyc_gent_sit', 14)]
# near the lens the bare-head repaints read as painted domes, so within NEAR_M only drawn hats (top hats as drawn, the
# bowler repaints, which hold up) - the spec's own rule: keep a repaint that looks fake large far from the lens
SEN_NEAR = [('nyc_gent_sit', 34), ('fh_gent_i', 30), ('fh_gent_f', 18), ('fh_gent_g', 18)]
SEN_MID = [('fh_gent_d', 34), ('fh_gent_e', 30), ('fh_gent_h', 24), ('nyc_gent_sit', 12)]     # no painted bald domes here
NEAR_M, MID_M = 4.0, 8.0


def pick_sen(rp_, avoid, dist=99.0):
    tab = SEN_NEAR if dist < NEAR_M else (SEN_MID if dist < MID_M else SEN_SIT)
    tot = sum(w for n_, w in tab if n_ != avoid)
    r = rp_.random() * tot
    for n_, w in tab:
        if n_ == avoid:
            continue
        r -= w
        if r <= 0:
            return n_
    return tab[0][0]


# ================================================================ the cameras of the four pieces
LENS = {'s1': 40.0, 's3': 36.0, 's4a': 50.0, 's4b': 50.0}[CAMN]
if CAMN == 's1':
    CK = [(0.0, envv('S1A', (5.72, -7.05, 1.62)), envv('S1AA', (-3.6, -1.9, -0.25))),
          (N / FPS, envv('S1B', (6.45, -6.70, 1.65)), envv('S1BA', (-3.2, -1.5, -0.2)))]
elif CAMN == 's3':
    t0_, t1_ = SEG['s3'][0] / FPS, SEG['s3'][1] / FPS
    CK = [(t0_, envv('S3A', (-6.95, -4.75, 1.45)), envv('S3AA', (3.0, 2.0, 0.3))),
          (t1_, envv('S3B', (-6.4, -4.1, 1.40)), envv('S3BA', (3.2, 1.6, 0.3)))]
# the tally sheet on the clerks' long desk (top z 1.42); the writer faces south, so the sheet's right is world -x and its
# top is world -y; the camera sits on the writer's side (north), a little to his left (east)
SHEET_W, SHEET_H = 0.20, 0.26
SHEET_C = Vector((0.55, 4.08, 1.42 + 0.0012))
SR, SU = Vector((-1, 0, 0)), Vector((0, -1, 0))


def sheet_pt(x_cm, y_cm, lift=0.0):
    """a point on the sheet in cm from its bottom-left corner (as the writer reads it)"""
    return SHEET_C + SR * (x_cm / 100 - SHEET_W / 2) + SU * (y_cm / 100 - SHEET_H / 2) + Vector((0, 0, lift))


BLOCK = Vector((0.42, 5.84, 2.13))           # the sounding block on the presiding officer's desk (top z 2.13)
CAMPT = {'s1': None, 's3': None, 's4a': sheet_pt(10, 12) + Vector((0, 0.3, 0.3)), 's4b': BLOCK + Vector((0.35, 0.22, 0.07))}[CAMN]
if CAMN in ('s1', 's3'):
    CAMPT = CK[0][1].lerp(CK[1][1], 0.5)

# ================================================================ the senators
rp5 = random.Random(1899 if DEBATE else 206)
# desks too near the lens path: no senator, chair hidden (s1 / s3 shoot from inside a row)
cam_samples = [path_keys(CK, f)[0] for f in range(0, N, 12)] if CAMN in ('s1', 's3') else []
seated = []
last = None
if 'desktops' in bpy.data.objects:                        # the base dressing: redone per desk here (hidden desks lose theirs)
    bpy.data.objects['desktops'].hide_render = True
mbd5 = MB()
near_dressed = 0
for (root, x, y, z, ar, row) in DESKS:
    chair = Vector((x + 0.6 * math.sin(ar), y - 0.6 * math.cos(ar), z))
    face = math.degrees(math.atan2(-math.sin(ar), math.cos(ar)))
    dcam = min([(chair - c).to_2d().length for c in cam_samples] or [99])
    ddesk = min([(Vector((x, y, z)) - c).to_2d().length for c in cam_samples] or [99])
    for ch in root.children:
        if any(ch.name.endswith(s) for s in ('seat', 'cbase', 'cback', 'carm-1', 'carm1')):
            ch.hide_render = True
    if ddesk < float(os.environ.get('CLRD', 0.75)):
        hide_desk(root)
        continue
    if dcam < float(os.environ.get('CLRC', 1.6)):
        # the camera's own row: empty desks, dressed (the soft foreground)
        dress_desk(mbd5, root, x, y, z, ar, 400 + len(seated) + near_dressed, ink=True)
        near_dressed += 1
        continue
    # a senator whose card would sit right at the lens edge (a soft hand-and-knee fragment): leave the seat empty
    edge = False
    for f_ in range(0, N, 24) if CAMN in ('s1', 's3') else []:
        cpx, apx = path_keys(CK, f_)
        pr_ = proj(chair + Vector((0, 0, 0.6)), cpx, apx, LENS)
        if pr_ and pr_[2] < 2.2 and abs(pr_[0]) < 0.75:
            edge = True
    if edge or rp5.random() > (0.95 if DEBATE else 1.01):
        dress_desk(mbd5, root, x, y, z, ar, 700 + len(seated), ink=False)
        continue
    dress_desk(mbd5, root, x, y, z, ar, 900 + len(seated), ink=rp5.random() < 0.3)
    nm_ = pick_sen(rp5, last, (chair - CAMPT).length)
    last = nm_
    seated.append((root, chair, face, ar, nm_, row))
mbd5.build('desktops_r5')
print('R5 seated', len(seated), 'near desks dressed', near_dressed, flush=True)

risers, turners = {}, {}
SPK = None
if CAMN == 's1':
    cp_, ap_ = CK[0][1].lerp(CK[1][1], 0.5), CK[0][2].lerp(CK[1][2], 0.5)
    # the speaker: on his feet beside a desk on the far side, 7-11 m out, right of centre
    cams3 = [(CK[0][1].lerp(CK[1][1], u), CK[0][2].lerp(CK[1][2], u)) for u in (0.0, 0.5, 1.0)]

    def occl(s):
        sp = s[1] + Vector((math.cos(s[3]), math.sin(s[3]), 0)) * 0.45
        bad = 0.0
        for cpx, apx in cams3:
            h0 = proj(sp + Vector((0, 0, 1.55)), cpx, apx, LENS)
            h1 = proj(sp + Vector((0, 0, 1.05)), cpx, apx, LENS)
            if not h0 or abs(h0[0]) > 0.4:
                bad += 5
                continue
            for o in seated:
                if o is s:
                    continue
                t_ = proj(o[1] + Vector((0, 0, 1.25)), cpx, apx, LENS)
                if t_ and t_[2] < h0[2] and abs(t_[0] - h0[0]) < 0.035 + 0.25 / t_[2] and t_[1] > h1[1]:
                    bad += 1 + (t_[1] - h1[1]) * 20
        return bad
    cands = []
    for s in seated:
        pr = proj(s[1] + Vector((0, 0, 1.0)), cp_, ap_, LENS)
        if pr and 6.0 < pr[2] < 11.5 and -0.05 < pr[0] < 0.3:
            cands.append((occl(s) * 3 + abs(pr[0] - 0.14) + 0.02 * abs(pr[2] - 8.5), s))
    if cands:
        print('R5 speaker candidates', sorted(round(c[0], 2) for c in cands)[:5], flush=True)
    if cands:
        SPK = min(cands, key=lambda c: c[0])[1]
        seated.remove(SPK)
    # three near senators turn toward him in turn
    near = sorted([s for s in seated if (proj(s[1] + Vector((0, 0, 1.0)), cp_, ap_, LENS) or (9, 9, 99))[2] < 5.5
                   and abs((proj(s[1] + Vector((0, 0, 1.0)), cp_, ap_, LENS) or (9, 9, 99))[0]) < 0.42], key=lambda s: (s[1] - cp_).length)
    for i, s in enumerate(near[:3]):
        turners[id(s)] = BT['speak'][0] + 0.6 + i * 1.7 + rp5.uniform(-0.15, 0.15)
elif CAMN == 's3':
    cp_, ap_ = CK[0][1].lerp(CK[1][1], 0.5), CK[0][2].lerp(CK[1][2], 0.5)
    # the roll call: the visible senators of the two rows in front, top-hat men (the only seated set with a matching
    # standing drawing: nyc_gent_sit -> nyc_gent), rising in turn across the frame in the truck's direction
    cand = []
    for s in seated:
        pr = proj(s[1] + Vector((0, 0, 1.3)), cp_, ap_, LENS)
        if pr and 1.8 < pr[2] < 11.0 and -0.44 < pr[0] < 0.44:
            cand.append((pr[0], pr[2], s))
    cand.sort(key=lambda c: c[0])
    # thin to one in every ~0.07 of frame width, nearest first within a slot
    picked, lastx = [], -9
    for x_, z_, s in sorted(cand, key=lambda c: c[0]):
        if x_ - lastx >= float(os.environ.get('RISEGAP', 0.045)):
            picked.append((x_, z_, s))
            lastx = x_
    order = [p[2] for p in picked]
    near_ = [c for c in cand if c[1] < 3.6 and c[0] < 0.36]
    if near_:
        big = min(near_, key=lambda c: c[1])[2]
        if big in order:
            order.remove(big)
        order.append(big)
    nR = len(order)
    r0, r1 = SEG['s3'][0] / FPS + 0.55, SEG['s3'][1] / FPS - 0.5
    for i, s in enumerate(order):
        risers[id(s)] = r0 + (r1 - r0) * i / max(1, nR - 1) + rp5.uniform(-0.06, 0.06)
    print('R5 risers', nR, [round(v, 2) for v in sorted(risers.values())], flush=True)

n_sen = 0
for s in seated:
    root, chair, face, ar, nm_, row = s
    br = (rp5.uniform(0.004, 0.008), rp5.uniform(3.5, 5), rp5.uniform(0, 6.3))
    sz = rp5.uniform(0.97, 1.03)
    if id(s) in risers:
        nm_ = 'nyc_gent_sit'
        cell, flip = pick(nm_, face, chair, CAMPT, 'ps')
        t0 = risers[id(s)]
        side = Vector((math.cos(ar), math.sin(ar), 0)) * 0.40          # beside the chair along the row, not on it
        # on the side nearer the frame's centre (a near riser must not stand up out of the frame)
        pa_, pb_ = proj(chair + side + Vector((0, 0, 1.0)), cp_, ap_, LENS), proj(chair - side + Vector((0, 0, 1.0)), cp_, ap_, LENS)
        foot2 = chair + side if (pa_ and pb_ and abs(pa_[0]) <= abs(pb_[0])) else chair - side
        sc2, sf2 = pick('nyc_gent', face, foot2, CAMPT)
        up = rp5.uniform(1.5, 2.3)
        hero(f'sen{root.name}', chair, CAMPT, [(0, nm_, cell, flip), (t0, 'nyc_gent', sc2, sf2), (t0 + up, nm_, cell, flip)], 1.7, sz,
             off=lambda t, t0=t0, up=up, d=foot2 - chair: (d if t0 <= t < t0 + up else Vector()) +
             (Vector((0, 0, -0.018)) if t0 - 2 / FPS <= t < t0 else Vector()), breath=br)
    elif id(s) in turners and SPK is not None:
        cell, flip = pick(nm_, face, chair, CAMPT, 'ps')
        t0 = turners[id(s)]
        to_s = SPK[1].to_2d() - chair.to_2d()
        c2, f2 = pick(nm_, math.degrees(math.atan2(to_s.x, to_s.y)), chair, CAMPT, 'ps')
        if c2 == cell and f2 == flip:
            c2, f2 = ('ps2' if cell != 'ps2' else 'ps1'), flip
        hero(f'sen{root.name}', chair, CAMPT, [(0, nm_, cell, flip), (t0, nm_, c2, f2)], 1.7, sz,
             off=lambda t, t0=t0: Vector((0, 0, -0.012)) if t0 - 2 / FPS <= t < t0 else Vector(), breath=br)
    else:
        cell, flip = pick(nm_, face, chair, CAMPT, 'ps')
        o = scard(f'sen{root.name}', nm_, cell, flip, chair, CAMPT, 1.7, sz, br)
        o.location = anchored(nm_, cell, flip, chair, CAMPT, 1.7, sz)
    n_sen += 1
print('R5 senators', n_sen, flush=True)

if SPK is not None:
    root, chair, face, ar, nm_, row = SPK
    spk_ = chair + Vector((math.cos(ar), math.sin(ar), 0)) * 0.45
    pd = proj(Vector((0, 7.0, 1.5)), cp_, ap_, LENS)
    ps_ = proj(spk_ + Vector((0, 0, 1.5)), cp_, ap_, LENS)
    fl = not (pd and ps_ and pd[0] > ps_[0])                 # his open hand toward the chair, on screen
    a_ = BT['speak']
    hero('speaking', spk_, CAMPT, [(0, 'businessman', 'pa1', fl), (a_[1], 'businessman', 'pa2', fl), (a_[2], 'businessman', 'pa1', fl)],
         1.7, 1.02, breath=(0.006, 4.2, 0.3))
    print('R5 speaker at', tuple(round(v, 2) for v in spk_), 'flip', fl, flush=True)

# the dais people: the clerk (head turns with the roll in s3), the presiding officer, a second clerk
clerk = Vector((0.9, 4.75, 0.3))
cc_, cf_ = pick('gentleman', 180, clerk, CAMPT)
st_ = [(0, 'gentleman', cc_, cf_)]
if CAMN == 's3':
    for k in range(5):
        t0 = 0.6 + k * 1.3
        st_ += [(t0, 'gentleman', 'ta2', k % 2 == 0), (t0 + 0.7, 'gentleman', cc_, cf_)]
if CAMN != 's4a':
    hero('clerk', clerk, CAMPT, st_, 1.7)
if CAMN != 's4b':
    scard('presiding', 'businessman', pick('businessman', 180, (0, 6.75), CAMPT)[0], False, Vector((0.0, 6.75, 0.85)), CAMPT, 1.7)
if CAMN not in ('s4a',):
    scard('clerk2', 'nyc_gent', pick('nyc_gent', 180, (-1.6, 4.75), CAMPT)[0], True, Vector((-1.6, 4.75, 0.3)), CAMPT, 1.7)

# ================================================================ s1 / s3 cameras
if CAMN in ('s1', 's3'):
    CUSTOM[CAMN] = []
    for f in range(NK):
        p, a = path_keys(CK, f)
        CUSTOM[CAMN].append((p, a, LENS))
    # focus: the nearest row of senators in view at the middle of the move
    fd = []
    for s in seated:
        pr = proj(s[1] + Vector((0, 0, 1.0)), cp_, ap_, LENS)
        if pr and abs(pr[0]) < 0.3 and pr[2] > 1.2:
            fd.append(pr[2])
    fdist = sorted(fd)[min(2, len(fd) - 1)] if fd else 3.0
    if CAMN == 's3':
        fdist = sorted(fd)[min(1, len(fd) - 1)] if fd else 3.0
    FOCUS[CAMN] = [(0.0, float(os.environ.get('FOC', fdist)))]
    FSTOP[CAMN] = float(os.environ.get('FSTOP', 2.2 if CAMN == 's1' else 2.4))
    print('R5 focus', round(fdist, 2), flush=True)
    # size check: the nearest visible senators' height in frame (fraction of the frame height)
    hs = []
    for s in seated:
        pr0 = proj(s[1], cp_, ap_, LENS)
        pr1 = proj(s[1] + Vector((0, 0, 1.25)), cp_, ap_, LENS)
        if pr0 and pr1 and abs(pr1[0]) < 0.48 and pr0[2] > 0.8:
            hs.append(((pr1[1] - pr0[1]) / 0.5625, pr0[2]))
    print('R5 senator heights (frac of frame h, depth):', [(round(h, 2), round(z, 1)) for h, z in sorted(hs, reverse=True)[:6]], flush=True)

# ================================================================ s4a: the tally sheet, the pen, the lamp
if CAMN == 's4a':
    import bpy
    ASSET = os.path.join(HERE, 'assets', 'tally_sheet.png')
    tm = bpy.data.materials.new('tally_sheet')
    tm.use_nodes = True
    nt = tm.node_tree
    b_ = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(ASSET)
    tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b_.inputs['Base Color'])
    b_.inputs['Roughness'].default_value = 0.85
    for k in ('Specular IOR Level', 'Specular'):
        if k in b_.inputs:
            b_.inputs[k].default_value = 0.15
    sheet = quad('tally', SHEET_C, SR, SU, SHEET_W, SHEET_H, tm)
    # a second sheet under it, offset (the paper has depth), and the green baize writing pad
    mbs = MB()
    pad_c = SHEET_C + Vector((0.01, -0.005, -0.0012))
    mbs.obox(pad_c + Vector((0, 0, -0.0009)), (0.19, 0.2, 0.0011), 0, '#2f4a3a')
    mbs.obox(SHEET_C + Vector((-0.012, 0.008, -0.0006)), (SHEET_W / 2, SHEET_H / 2, 0.0003), 3.5, '#d8ccb0')
    # the ink pot beyond the sheet's top-left (the writer's left = world +x), its brass lid tipped open
    ip = sheet_pt(-3.0, 21.5) + Vector((0, 0, 0))
    mbs.obox(ip + Vector((0, 0, 0.003)), (0.045, 0.045, 0.003), 8, '#3a2a1c')
    mbs.obox(ip + Vector((0, 0, 0.026)), (0.026, 0.026, 0.021), 8, '#1e2a2e', rx=0, ry=0)
    for k_ in range(4):                                                # the faceted shoulders
        a_ = math.radians(8 + 90 * k_)
        mbs.obox(ip + Vector((0.026 * math.cos(a_), 0.026 * math.sin(a_), 0.026)), (0.002, 0.024, 0.02), 8 + 90 * k_, '#33454a')
    mbs.cyl(ip + Vector((0, 0, 0.047)), ip + Vector((0, 0, 0.056)), 0.015, 0.013, '#b08a3e', n=12)
    mbs.cyl(ip + Vector((0, 0, 0.0562)), ip + Vector((0, 0, 0.0575)), 0.011, 0.011, '#070606', n=12)
    lid0 = ip + Vector((0.0, 0.013, 0.057))
    mbs.cyl(lid0, lid0 + Vector((0.0, 0.006, 0.026)), 0.014, 0.014, '#c09848', n=12)
    # a closed ledger at the near-left (the soft foreground), a pen-wiper, scattered slips
    led = sheet_pt(-9.5, -9.0)
    mbs.obox(led + Vector((0, 0, 0.012)), (0.11, 0.15, 0.012), -6, '#4a2620')
    mbs.obox(led + Vector((0, 0, 0.0245)), (0.112, 0.152, 0.0008), -6, '#5c3028')
    mbs.obox(led + Vector((0.0, 0, 0.012)), (0.107, 0.147, 0.0105), -6, '#e4dcc4')
    for k_ in range(3):
        mbs.obox(sheet_pt(24 + 3 * k_, 6 + 7 * k_, 0.0) + Vector((0, 0, 0.0004 + 0.0004 * k_)), (0.05, 0.035, 0.0003), 20 * k_ - 12,
                 ('#e8e0cc', '#ded4bc', '#ece4d0')[k_])
    # the lamp's brass foot at the top-right corner, soft
    lf_ = sheet_pt(31.0, 31.0)
    mbs.cyl(lf_, lf_ + Vector((0, 0, 0.02)), 0.07, 0.06, '#9a7a38', n=16)
    mbs.cyl(lf_ + Vector((0, 0, 0.02)), lf_ + Vector((0, 0, 0.3)), 0.012, 0.012, '#b08a3e', n=10)
    mbs.build('tally_props')
    # ink: the strokes of the two totals as curves with a flat bevel, revealed along their length (bevel_factor_end)
    inkm = bpy.data.materials.new('ink')
    inkm.use_nodes = True
    bi = inkm.node_tree.nodes['Principled BSDF']
    bi.inputs['Base Color'].default_value = (0.012, 0.010, 0.012, 1)
    bi.inputs['Roughness'].default_value = 0.22
    for k in ('Specular IOR Level', 'Specular'):
        if k in bi.inputs:
            bi.inputs[k].default_value = 0.6

    def catmull(pts, n=10):
        out = []
        P_ = [pts[0]] + pts + [pts[-1]]
        for i in range(1, len(P_) - 2):
            p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
            for k_ in range(n):
                t = k_ / n
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        out.append(pts[-1])
        return out
    # handwritten digits in a unit box (height 1), slanted; each a list of strokes
    DIG = {
        '5': [[(0.16, 1.0), (0.12, 0.78), (0.08, 0.56)] + [(0.08, 0.56), (0.32, 0.66), (0.56, 0.58), (0.64, 0.36), (0.54, 0.1), (0.3, 0.0), (0.08, 0.06)],
              [(0.16, 1.0), (0.38, 1.01), (0.64, 1.03)]],
        '7': [[(0.02, 0.95), (0.3, 0.99), (0.64, 1.0), (0.5, 0.7), (0.36, 0.36), (0.26, 0.0)]],
        '2': [[(0.04, 0.76), (0.16, 0.95), (0.38, 1.01), (0.58, 0.9), (0.6, 0.68), (0.44, 0.44), (0.18, 0.18), (0.0, 0.0), (0.3, 0.02), (0.66, 0.03)]],
    }
    DH, DW = 2.15, 1.5                       # digit height, advance (cm)
    strokes = []                             # (frames f0..f1, [world points])

    def write(num, x0, y0, f0, f1):
        segs = []
        for i, ch in enumerate(num):
            for st in DIG[ch]:
                pts = [Vector((x0 + i * DW + (px + 0.17 * py) * DH * 0.95, y0 + py * DH)) for px, py in st]
                # dedupe the joined points (a stroke that turns a corner)
                clean = [pts[0]]
                for q in pts[1:]:
                    if (q - clean[-1]).length > 1e-4:
                        clean.append(q)
                segs.append(catmull(clean, 8))
        L = [sum((b - a).length for a, b in zip(s, s[1:])) for s in segs]
        gap = 3                              # frames of lift between strokes
        tot = f1 - f0 - gap * (len(segs) - 1)
        f = f0
        for s, l_ in zip(segs, L):
            n_ = max(3, round(tot * l_ / sum(L)))
            strokes.append((f, f + n_, [sheet_pt(p.x, p.y) for p in s]))
            f += n_ + gap
    f57 = (F_(C_('s3', 5.96)), F_(C_('s3', 6.62)))
    f27 = (F_(C_('s3', 7.22)), F_(C_('s3', 7.92)))
    write('57', 3.7, 13.1, *f57)
    write('27', 13.7, 13.1, *f27)
    print('R5 tally strokes', [(a, b) for a, b, _ in strokes], flush=True)
    for i, (fa, fb, pts) in enumerate(strokes):
        cu = bpy.data.curves.new(f'inkc{i}', 'CURVE')
        cu.dimensions = '3D'
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for k_, p in enumerate(pts):
            sp.points[k_].co = (p.x, p.y, p.z + 0.0003, 1)
        cu.bevel_depth = 0.00068
        cu.bevel_resolution = 1
        cu.bevel_factor_mapping_end = 'SPLINE'
        cu.use_fill_caps = True
        ob = bpy.data.objects.new(f'ink{i}', cu)
        sc.collection.objects.link(ob)
        ob.data.materials.append(inkm)
        ob.visible_shadow = False
        for f in range(SEG['s4a'][0], SEG['s4a'][1] + 1):
            u = min(1.0, max(0.0, (f - fa) / max(1, fb - fa)))
            cu.bevel_factor_end = max(0.0005, u)
            cu.keyframe_insert('bevel_factor_end', frame=f)
            ob.hide_render = f < fa
            ob.keyframe_insert('hide_render', frame=f)
        for fc in cu.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        _const(ob)
    # the pen: a steel nib on a black holder that runs out of the frame toward the writer's right hand
    TIPOFF = Vector((0, 0, 0))
    pen = empty('pen', (0, 0, 0))
    mbp = MB()
    axis = (SR * 0.62 - SU * 0.12 + Vector((0, 0, 0.78))).normalized()
    # the steel nib: a flat, curved blade tapering to the point, a slit and a breather hole (as a dark dash)
    sd_ = axis.cross(Vector((0, 0, 1))).normalized()
    nm_v = axis.cross(sd_).normalized()
    ring = []
    for i_, t_ in enumerate((0.0, 0.15, 0.4, 0.7, 1.0)):
        c_ = axis * (0.03 * t_)
        w_ = 0.0002 + 0.0026 * min(1.0, t_ * 1.15)
        ring.append([c_ + sd_ * (w_ * math.cos(a_)) + nm_v * (w_ * 0.28 * math.sin(a_) + 0.0009 * t_ * math.cos(a_) ** 2)
                     for a_ in [2 * math.pi * k_ / 10 for k_ in range(10)]])
    vs_, fs_ = [], []
    for i_ in range(len(ring)):
        vs_ += [tuple(v) for v in ring[i_]]
    for i_ in range(len(ring) - 1):
        for k_ in range(10):
            fs_.append((i_ * 10 + k_, i_ * 10 + (k_ + 1) % 10, (i_ + 1) * 10 + (k_ + 1) % 10, (i_ + 1) * 10 + k_))
    mbp.poly(vs_, fs_, '#7c8288')
    mbp.cyl(axis * 0.0015 + nm_v * 0.0004, axis * 0.011 + nm_v * 0.0009, 0.00022, 0.00022, '#1a1a1c', n=4)   # the slit
    pob = mbp.build('pennib', parent=pen)
    mbh = MB()
    mbh.cyl(axis * 0.028, axis * 0.038, 0.0027, 0.0029, '#3a3a3c', n=12)            # the ferrule (blackened)
    mbh.cyl(axis * 0.038, axis * 0.052, 0.003, 0.003, '#1c1614', n=12)              # the grip
    mbh.cyl(axis * 0.052, axis * 0.22, 0.0027, 0.0021, '#2a1810', n=12)             # the holder (dark varnished wood)
    hob = mbh.build('penholder', parent=pen)
    # no cast shadow from the pen (EEVEE legacy: per material): its wedge on the paper read as a dark fan
    for ob_ in (pob, hob):
        for i_, m_ in enumerate(ob_.data.materials):
            m2 = m_.copy()
            m2.shadow_method = 'NONE'
            ob_.data.materials[i_] = m2
    # the tip's path: on the stroke front while writing, lifted 4-6 mm between strokes, poised before and after
    tip = {}
    rest0 = strokes[0][2][0] + Vector((0.004, 0.006, 0.007))
    for i, (fa, fb, pts) in enumerate(strokes):
        L = [0.0]
        for a, b in zip(pts, pts[1:]):
            L.append(L[-1] + (b - a).length)
        for f in range(fa, fb + 1):
            u = (f - fa) / max(1, fb - fa) * L[-1]
            j = max(k_ for k_ in range(len(L)) if L[k_] <= u + 1e-9)
            j = min(j, len(pts) - 2)
            w_ = (u - L[j]) / max(1e-9, L[j + 1] - L[j])
            tip[f] = pts[j].lerp(pts[j + 1], min(1.0, w_))
    keysf = sorted(tip)
    f0, f1 = SEG['s4a']
    for f in range(f0, f1 + 1):
        if f in tip:
            p = tip[f]
        else:
            prev = [k_ for k_ in keysf if k_ < f]
            nxt = [k_ for k_ in keysf if k_ > f]
            if not prev:                                 # poised over the first stroke, settling in
                u = smoother((f - f0) / max(1, keysf[0] - f0))
                p = rest0.lerp(tip[keysf[0]], u) + Vector((0, 0, 0.004 * (1 - u)))
            elif not nxt:                                # done: the pen lifts a little and eases away
                u = smoother((f - keysf[-1]) / 14)
                p = tip[keysf[-1]] + Vector((-0.012, 0.004, 0.012)) * u
            else:
                a, b = prev[-1], nxt[0]
                u = smoother((f - a) / (b - a))
                h = 0.006 if (b - a) > 6 else 0.0035
                p = tip[a].lerp(tip[b], u) + Vector((0, 0, h * math.sin(math.pi * u)))
        pen.location = p
        pen.keyframe_insert('location', frame=f)
    # screen-space contact shadows (set on every light by the look finish) drew a long grey wedge off the pen: off here
    def _no_contact(scene, *a_):
        for l_ in bpy.data.lights:
            l_.use_contact_shadow = False
    bpy.app.handlers.render_pre.append(_no_contact)
    bpy.app.handlers.frame_change_post.append(_no_contact)
    # the lamp (a shaded desk lamp off the top-right, the writer's left-front): warm, soft; a cool bounce from the room
    lm = bpy.data.lights.new('desklamp', 'SPOT')
    lm.energy, lm.color, lm.spot_size, lm.spot_blend, lm.shadow_soft_size = float(os.environ.get('LAMPW', 7.0)), (1.0, 0.8, 0.55), math.radians(46), 1.0, 0.01
    lmo = bpy.data.objects.new('desklamp', lm)
    sc.collection.objects.link(lmo)
    lmo.location = sheet_pt(-12.0, 34.0) + Vector((0, 0, 0.6))
    for ln_, k_ in (('skylight', 0.5), ('galfill', 0.5), ('floorpool', 0.4)):
        if ln_ in bpy.data.lights:
            bpy.data.lights[ln_].energy *= k_
    lmo.rotation_euler = (sheet_pt(10, 15) - lmo.location).to_track_quat('-Z', 'Y').to_euler()
    # the camera: from the writer's side, over his left shoulder, a slow drift from YEAS to NAYS and a slight push
    p_a, p_b = sheet_pt(6.5, 1.0) + Vector((0.0, 0.0, 0.0)), sheet_pt(12.0, 2.5)
    camA = sheet_pt(7.0, 1.5, 0.265)
    camB = sheet_pt(11.0, 3.0, 0.24)
    aimA, aimB = sheet_pt(8.2, 16.6), sheet_pt(11.6, 16.2)
    keys = [(f0 / FPS, envv('S4AA', camA), envv('S4AAA', aimA)), (f1 / FPS, envv('S4AB', camB), envv('S4ABA', aimB))]
    CUSTOM['s4a'] = []
    for f in range(NK):
        p, a = path_keys(keys, max(f, f0))
        CUSTOM['s4a'].append((p, a, LENS))
    FOCUS['s4a'] = [(0.0, sheet_pt(8.0, 11.0))]
    FOCUS['s4a'] = [(f0 / FPS, sheet_pt(7.0, 15.0)), (f1 / FPS, sheet_pt(12.5, 15.0))]
    FSTOP['s4a'] = float(os.environ.get('FSTOP', 2.8))

# ================================================================ s4b: the gavel comes down
if CAMN == 's4b':
    import bpy
    f0, f1 = SEG['s4b']
    mbg = MB()
    WOOD, WOOD2, BRASS = '#4a2416', '#5e2e1c', '#9c7a36'
    # round 6: GAVEL2D=1 renders the clean plate for the 2D card gavel (ep3/tools/gavel2d.py in the style repo): no 3D
    # gavel, block, wear patch, dust, glow, lamp flash, shake or black; the card block and the strike are drawn in 2D
    G2D = bool(os.environ.get('GAVEL2D'))
    # the sounding block: a turned disc with a chamfered top and a bead
    for (z0, z1, r0, r1, col) in ((0.0, 0.004, 0.056, 0.058, WOOD), (0.004, 0.017, 0.058, 0.058, WOOD2), (0.017, 0.02, 0.058, 0.054, WOOD),
                                  (0.02, 0.023, 0.054, 0.05, WOOD2)):
        if G2D:
            break
        mbg.cyl(BLOCK + Vector((0, 0, z0)), BLOCK + Vector((0, 0, z1)), r0, r1, col, n=28)
    if not G2D:
        mbg.cyl(BLOCK + Vector((0, 0, 0.0095)), BLOCK + Vector((0, 0, 0.0115)), 0.0592, 0.0592, BRASS, n=28)
    BTOP = BLOCK + Vector((0, 0, 0.023))
    # the desk top around it: the order of business, a closed journal, the inkstand, the wear patch where it lands
    mbg.obox(BLOCK + Vector((-0.2, -0.05, 0.0015)), (0.11, 0.08, 0.0012), 12, '#c9c0aa')
    mbg.obox(BLOCK + Vector((-0.22, -0.04, 0.0032)), (0.105, 0.075, 0.0012), 4, '#bfb6a0')
    mbg.obox(BLOCK + Vector((-0.30, 0.30, 0.02)), (0.13, 0.09, 0.02), -18, '#4a2620')
    mbg.obox(BLOCK + Vector((-0.30, 0.30, 0.0405)), (0.132, 0.092, 0.0008), -18, '#5c3028')
    ik = BLOCK + Vector((-0.34, 0.12, 0.0))
    mbg.obox(ik + Vector((0, 0, 0.006)), (0.08, 0.05, 0.006), 30, '#3a2a1c')
    mbg.obox(ik + Vector((0.02, 0, 0.032)), (0.022, 0.022, 0.02), 75, '#283236')
    mbg.cyl(ik + Vector((0.02, 0, 0.052)), ik + Vector((0.02, 0, 0.06)), 0.016, 0.014, BRASS, n=10)
    if not G2D:
        mbg.obox(BLOCK + Vector((0, 0, 0.0004)), (0.075, 0.075, 0.0003), 0, '#3e2416')
    mbg.build('gavel_desk')
    # the gavel, in its own frame: the head's axis along local x, the handle up local z to the hand (the pivot)
    gv = empty('gavel', (0, 0, 0))
    mgv = MB()
    HL, HR = 0.105, 0.026
    prof = [(-0.5, 0.86), (-0.47, 1.0), (-0.36, 1.0), (-0.33, 0.9), (-0.3, 0.9), (-0.27, 0.97), (-0.08, 0.97), (-0.06, 0.88),
            (0.06, 0.88), (0.08, 0.97), (0.27, 0.97), (0.3, 0.9), (0.33, 0.9), (0.36, 1.0), (0.47, 1.0), (0.5, 0.86)]
    for (u0, r0), (u1, r1) in zip(prof, prof[1:]):
        col = BRASS if (abs(u0) > 0.29 and abs(u1) > 0.29 and abs(u0) < 0.37 and abs(u1) < 0.37) else (WOOD2 if abs(u0) < 0.3 else WOOD)
        mgv.cyl(Vector((u0 * HL, 0, 0)), Vector((u1 * HL, 0, 0)), r0 * HR, r1 * HR, col, n=20)
    mgv.cyl(Vector((0, 0, HR * 0.8)), Vector((0, 0, 0.05)), 0.0085, 0.0075, WOOD2, n=10)
    mgv.cyl(Vector((0, 0, 0.05)), Vector((0, 0, 0.3)), 0.0075, 0.011, WOOD, n=10)
    mgv.build('gavelmesh', parent=gv)
    for ob_ in gv.children:
        ob_.data.polygons.foreach_set('use_smooth', [True] * len(ob_.data.polygons))
    # the swing, seen from the side (the camera east of the block looking west): the officer stands north of the desk,
    # so the hand (the pivot) is up and to the right of frame; the head swings in the screen plane. The pivot itself rises
    # with the wind-up (the forearm lifts) and drops on the blow; the head's lower face meets the block at STRIKE
    PIV0 = BTOP + Vector((0, 0.03, HR + 0.28))
    ARM0 = (BTOP + Vector((0, 0, HR))) - PIV0

    def gavel_at(ang, lift):
        piv = PIV0 + Vector((0, 0.03, 0.13)) * lift
        R_ = Matrix.Rotation(math.radians(ang), 4, 'X')               # + raises the head toward the hand (north)
        hd = piv + (R_ @ ARM0.to_4d()).to_3d()
        up = (piv - hd).normalized()
        ha = Vector((1, 0, 0)).cross(up).normalized()                 # the head's axis: across the handle, in the swing plane
        M = Matrix((ha, up.cross(ha), up)).transposed().to_4x4()
        M.translation = hd
        return M
    # held raised with a hand-held drift, the wind-up (up and out of the top), the blow (3 frames, accelerating), a small
    # rebound, the settle
    wind0, wind1 = STRIKE - 11, STRIKE - 4
    ANG, LIFT = {}, {}
    for f in range(f0, f1 + 1):
        hold_a = 24.0 + 1.5 * math.sin((f - f0) / 9.0) + 0.7 * math.sin((f - f0) / 3.7)
        hold_l = 0.25 + 0.04 * math.sin((f - f0) / 11.0)
        if f < wind0:
            a, l_ = hold_a, hold_l
        elif f < wind1:
            u = smoother((f - wind0) / (wind1 - wind0))
            a, l_ = hold_a + (46.0 - hold_a) * u, hold_l + (0.62 - hold_l) * u
        elif f < STRIKE:
            u = (f - wind1) / (STRIKE - wind1)
            a, l_ = 46.0 * (1 - u * u), 0.62 * (1 - u ** 1.5)
        elif f == STRIKE:
            a, l_ = 0.0, 0.0
        else:
            k_ = f - STRIKE
            a, l_ = 6.0 * math.exp(-k_ / 1.6) * abs(math.sin(k_ * 1.25)), 0.0
        ANG[f], LIFT[f] = a, l_
    gv.rotation_mode = 'QUATERNION'
    for f in range(f0, f1 + 1):
        M = gavel_at(ANG[f], LIFT[f])
        gv.location = M.translation
        gv.rotation_quaternion = M.to_quaternion()
        gv.keyframe_insert('location', frame=f)
        gv.keyframe_insert('rotation_quaternion', frame=f)
    for fc in gv.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    # the beat: a puff of desk dust off the block, a flash of light on the strike
    DUSTM = emat('gdust', '#cfc4ae', 0.7)
    rd_ = random.Random(270)
    for k_ in range(60):
        a_ = rd_.uniform(0, 2 * math.pi)
        r0_ = rd_.uniform(0.035, 0.055)
        sp_ = rd_.uniform(0.02, 0.07)
        upv = rd_.uniform(0.004, 0.03)
        s_ = rd_.uniform(0.0003, 0.0009)
        ob = ico(f'gdust{k_}', (0, 0, 0), s_, '#ffffff', 1)
        ob.data.materials.clear()
        ob.data.materials.append(DUSTM)
        ob.visible_shadow = False
        for f in range(f0, f1 + 1):
            k2 = f - STRIKE
            if k2 < 0:
                ob.location = BTOP + Vector((0, 0, -0.01))
                ob.scale = (0.001, 0.001, 0.001)
            else:
                u = 1 - math.exp(-k2 / 2.2)
                ob.location = BTOP + Vector((math.cos(a_) * (r0_ * 0.6 + sp_ * u), math.sin(a_) * (r0_ * 0.6 + sp_ * u), 0.002 + upv * u - 0.004 * u * u))
                v_ = max(0.0, 1 - k2 / 5.0)
                ob.scale = (v_, v_, v_)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('scale', frame=f)
    glow = quad('gglow', BTOP + Vector((0, 0, 0.004)), (1, 0, 0), (0, 1, 0), 0.16, 0.16, grad_mat('gglowm', '#fff2d8', 0.8, 0.35, power=2.6))
    glow.visible_shadow = False
    show_between(glow, STRIKE / FPS, (STRIKE + 2) / FPS)
    # a warm practical on the dais (the officer's desk lamp) so the gavel reads against the soft room
    lk = bpy.data.lights.new('daislamp', 'SPOT')
    lk.energy, lk.color, lk.spot_size, lk.spot_blend, lk.shadow_soft_size = float(os.environ.get('LAMPW', 60)), (1.0, 0.82, 0.58), math.radians(60), 0.8, 0.08
    lko = bpy.data.objects.new('daislamp', lk)
    sc.collection.objects.link(lko)
    lko.location = BTOP + Vector((-0.25, -0.35, 0.6))
    lko.rotation_euler = (BTOP - lko.location).to_track_quat('-Z', 'Y').to_euler()
    for f in range(f0, f1 + 1):                                   # the flash: the lamp jumps for two frames on the blow
        lk.energy = float(os.environ.get('LAMPW', 60)) * (1.0 if G2D else {0: 2.6, 1: 1.6, 2: 1.15}.get(f - STRIKE, 1.0))
        lk.keyframe_insert('energy', frame=f)
    # the camera: at desk height, a slow push in on the waiting block; on the strike a 3-frame shake
    camA = envv('S4BA', BLOCK + Vector((0.44, -0.07, 0.075)))
    camB = envv('S4BB', BLOCK + Vector((0.33, -0.05, 0.065)))
    aimA = envv('S4BAA', BTOP + Vector((-0.02, 0.0, 0.05)))
    aimB = envv('S4BBA', BTOP + Vector((-0.02, 0.0, 0.045)))
    keys = [(f0 / FPS, camA, aimA), (BLACK_F / FPS, camB, aimB)]
    SHAKE = {STRIKE: Vector((0.0, 0.0, -0.0045)), STRIKE + 1: Vector((0.0, -0.0025, 0.003)), STRIKE + 2: Vector((0.0, 0.001, -0.0012))}
    CUSTOM['s4b'] = []
    for f in range(NK):
        p, a = path_keys(keys, min(max(f, f0), BLACK_F))
        sh = Vector() if G2D else SHAKE.get(f, Vector())
        CUSTOM['s4b'].append((p + sh, a + sh * 0.6, LENS))
    FOCUS['s4b'] = [(0.0, BTOP + Vector((0, 0, 0.02)))]
    FSTOP['s4b'] = float(os.environ.get('FSTOP', 2.4))
    blk = quad('black', (0, 0, -0.02), (1, 0, 0), (0, 1, 0), 0.2, 0.2, emat('blackm', '#000000', 0.0))
    blk.parent = sc.camera
    show_between(blk, BLACK_F / FPS, 1e9)
    if G2D:
        hide_ = [blk, glow] + list(gv.children) + [o for o in bpy.data.objects if o.name.startswith('gdust')]
        for o in hide_:
            if o.animation_data:
                o.animation_data_clear()
            o.hide_render = o.hide_viewport = True
        print('R6 GAVEL2D plate: hid', len(hide_), 'objects', flush=True)

RAILOBS = ['capdetail_near', 'paraS', 'paraE']
LEAF_OB = None
