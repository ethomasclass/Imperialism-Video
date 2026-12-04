# Ep 3 ch 10 "Back to Balangiga" (ch1011_BUILDSPEC.md): exec'd by balangiga.py (CH10=1) just before the camera keys, in
# its namespace. Adds the ch 10 dressing (Sibley tents, the held men, the sweepers' street; the burned town, flattened
# tents and sooted facade; the belfry's floor opening, tackle and haulers), the ch 10 cameras (per-frame keys on the
# rig and aim, so every move is eased with no dead stop) and the flat cards (ch1011_kit.Fig).
#   CAM (CAM10): arrive10 beach10 tents10 sweep10 (ERA 1901, LOOK hot) | breakfast10 forest10 (1901, dawn) |
#                after10 (1901_empty, grey) | lower10 crackR (1901_empty, grey: the lowering; crackR = ch 12's crack half)
# Frames: every shot renders 24 frames of handle at each end: render frame f = shot-local frame f - 24 (crackR: ch 12's
# clock, T = f / 24 - 1.0).
import json
exec(compile(open(os.path.join(HERE, 'ch1011_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch1011_kit.py'), 'exec'), globals())
HD = 24
R10 = random.Random(1001)
CAMK = []


def L10(f):
    return f - HD


def setcam(fn):
    """fn(f) -> (pos, aim, lens) for every render frame; written as per-frame keys on the rig, aim and lens"""
    CAMK.clear()
    for f in range(NK):
        p, a, l = fn(f)
        CAMK.append((Vector(p), Vector(a), l))
    SHOTS[CAMN] = [(f / FPS, tuple(CAMK[f][0]), tuple(CAMK[f][1]), CAMK[f][2]) for f in range(NK)]


def CARD_CAM(f):
    f = max(0, min(NK - 1, f))
    p, a = CAMK[f][0], CAMK[f][1]
    fw = (a - p).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    return p, fw, rt, rt.cross(fw)


VERT = CAM10 == 'crackR'
PXW, PXH = (1056, 1080) if VERT else (1920, 1080)


def proj(pt, f):
    """(x from the left, y from the BOTTOM), 0..1 of the frame"""
    p, fw, rt, up = CARD_CAM(f)
    v = Vector(pt) - p
    z = max(1e-4, v.dot(fw))
    fpx = CAMK[f][2] / 20.25 * PXH if VERT else CAMK[f][2] / 36.0 * PXW
    return 0.5 + fpx * v.dot(rt) / z / PXW, 0.5 + fpx * v.dot(up) / z / PXH


def focus(fn):
    cam.data.dof.focus_object = None
    fkeys(cam.data, 'dof.focus_distance', 0, [max(0.2, fn(f)) for f in range(NK)], interp='LINEAR', squeeze=False)


def depth(pt, f):
    p, fw, rt, up = CARD_CAM(f)
    return (Vector(pt) - p).dot(fw)


def ease_path(p0, p1, f, n, a0=0.6, a1=0.1):
    """p0 -> p1 over the shot's local frames 0..n with Hermite end speeds (a0, a1 x the mean); the handles carry on at the
    end speeds (never a dead stop)"""
    p0, p1 = Vector(p0), Vector(p1)
    u = L10(f) / n
    if u < 0:
        e = a0 * u
    elif u > 1:
        e = 1.0 + a1 * (u - 1.0)
    else:
        e = k_ease(u, a0, a1)
    return p0 + (p1 - p0) * e


def remove_ob(name):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)


def strip_verts(name, inside):
    """delete the vertices of a mesh object for which inside(world co) is true (and their faces)"""
    ob = bpy.data.objects.get(name)
    if not ob or ob.type != 'MESH':
        return
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    M = ob.matrix_world
    dv = [v for v in bm.verts if inside(M @ v.co)]
    bmesh.ops.delete(bm, geom=dv, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


SUN = bpy.data.objects['sun']
DEFER = []


def smoke_later(*a, **kw):
    DEFER.append((a, kw))
T1, T2 = Vector((-10.2, 5.7, 0)), Vector((-7.6, -1.8, 0))
TENT_R = 2.75
US = 'us_c9'
CARDS10 = []


def gull(name, c, r, period, z, phase, col='#efeee8', span=1.1, dir_=1):
    """a small gull wheeling: a body and two wings flapping on ones (far: a few px)"""
    body = KB()
    body.ico((0, 0, 0), 0.12, col, sq=(0.7, 2.2, 0.6))
    ob = body.build(name)
    wings = []
    for s_ in (-1, 1):
        w = KB()
        w.poly([(0, -0.08, 0), (s_ * span / 2, -0.02, 0.02), (s_ * span / 2 * 0.9, 0.12, 0.02), (0, 0.12, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], col)
        wo = w.build(f'{name}_w{s_}', parent=ob)
        wings.append((wo, s_))
    X, Y, Z, RZ = [], [], [], []
    for f in range(NK):
        t = f / FPS
        a = dir_ * 2 * math.pi * t / period + phase
        X.append(c[0] + r * math.cos(a)); Y.append(c[1] + r * math.sin(a)); Z.append(z + 0.6 * math.sin(t * 0.9 + phase))
        RZ.append(a + (math.pi if dir_ > 0 else 0.0))
    for i, vv in enumerate((X, Y, Z)):
        fkeys(ob, 'location', i, vv, interp='LINEAR', squeeze=False)
    fkeys(ob, 'rotation_euler', 2, RZ, interp='LINEAR', squeeze=False)
    for wo, s_ in wings:
        fkeys(wo, 'rotation_euler', 1, [s_ * 0.5 * math.sin(2 * math.pi * f / FPS * 3.2 + phase) * (1.0 if (f // 30) % 3 else 0.15) for f in range(NK)], interp='LINEAR', squeeze=False)
    return ob


# ===================================================================================================== hot afternoon
HOT = LOOK_ == 'hot'
if HOT:
    SUN.data.shadow_cascade_max_distance = 140 if CAM10 == 'arrive10' else 60
    # nothing to eat or drink near the men: the mess tables' plates, cups and pots go
    for nm_ in ('huts_tables',):
        ob = bpy.data.objects.get(nm_)
        if ob:
            bad = {i for i, m_ in enumerate(ob.data.materials) if m_ and m_.name in ('#a8a8a0', '#8f9296', '#5d6268')}
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if fc.material_index in bad], context='FACES')
            bm.to_mesh(ob.data)
            bm.free()

# the two Sibley tents (whole in the afternoon, flattened the day after)
if HOT or (EMPTY and CAM10 == 'after10'):
    TB = KB()
    for k, c in enumerate((T1, T2)):
        sibley(TB, (c.x, c.y), seed=k + 3, door_yaw=math.pi, flat=EMPTY)
    TB.build('sibley_tents')

# ---- the held men (B1a far, B2): ~100 seated bal_man pb cards in a packed oval
CROWD10 = []
if HOT and CAM10 in ('arrive10', 'tents10'):
    rc = random.Random(143)
    C0 = Vector((-17.0, 2.3, 0))
    B2CAM = Vector((-27.0, 3.0, 0.9))
    G1P = Vector((-20.62, 4.24, 0))
    G2P = Vector((-10.0, 2.05, 0))
    pts = []
    for ix in range(40):
        for iy in range(30):
            x = C0.x - 7.4 + ix * 0.9 + rc.uniform(-0.2, 0.2) + (0.45 if iy % 2 else 0.0)
            y = C0.y - 5.4 + iy * 0.84 + rc.uniform(-0.18, 0.18)
            if ((x - C0.x) / 7.2) ** 2 + ((y - C0.y) / 5.1) ** 2 > 1.0:
                continue
            p = Vector((x, y, 0))
            if any((p - t).length < TENT_R + 0.35 for t in (T1, T2)):
                continue
            if (p - G1P).length < 0.9 or (p - G2P).length < 1.2 or (p - B2CAM).to_2d().length < 3.0:
                continue
            pts.append(p)
    for t in (T1, T2):                                       # 6-8 in each door's shadow
        for k in range(7):
            a = math.pi + rc.uniform(-0.28, 0.28)
            d_ = TENT_R + rc.uniform(-0.9, 0.2)
            pts.append(Vector((t.x + d_ * math.cos(a), t.y + d_ * math.sin(a), 0)))
    BACKS = ['pb4', 'pb5', 'pb6']
    FRONTS = ['pb1', 'pb2', 'pb3']
    last = {}
    for i, p in enumerate(pts):
        d_ = (p - B2CAM).to_2d().length
        if d_ < 7.0:
            pool = BACKS
        elif d_ < 11.0:
            pool = BACKS + FRONTS if d_ > 8.0 else BACKS + ['pb3']
        else:
            pool = FRONTS * 3 + BACKS
        for _ in range(12):
            cell, mi = rc.choice(pool), rc.random() < 0.5
            nb = [q for q in last if (Vector(q) - p).length < 1.1]
            if all(last[q] != (cell, mi) for q in nb):
                break
        last[tuple(p)] = (cell, mi)
        CROWD10.append(dict(p=p, cell=cell, mi=mi, d=d_, size=rc.uniform(0.95, 1.05),
                            tint=tuple(v * rc.uniform(0.92, 1.0) for v in rc.choice(((1.0, 0.99, 0.96), (0.95, 0.95, 0.94), (0.98, 0.93, 0.85), (0.92, 0.9, 0.87))))))
    print('CH10 held men', len(CROWD10), 'fronts within 6 m:', sum(1 for c in CROWD10 if c['d'] < 6 and c['cell'] in FRONTS), flush=True)

# ---- the sweepers' street (x -30..-18, y -24..-18): houses both sides, broom fans, brush piles, baskets, litter
if HOT:
    _HUT0 = HUT
    HUT = MB()
    for k, (x, y, yaw) in enumerate(((-28.0, -15.6, 0.0), (-21.5, -15.4, 4.0), (-27.0, -27.4, 180.0), (-20.5, -27.8, 176.0), (-14.5, -27.0, 182.0))):
        nipa_hut(x, y, yaw, w=3.8, d=4.0, fl=1.7, seed=40 + k)
    HUT.build('street_huts')
    HUT = _HUT0
    SB = KB()
    rs = random.Random(18)
    for k, (x, y) in enumerate(((-28.0, -17.8), (-21.5, -17.6), (-27.0, -25.2), (-20.5, -25.6))):
        SB.lathe((x + 1.2, y, 0.0), [(0.0, 0.0), (0.2, 0.02), (0.27, 0.2), (0.24, 0.42), (0.14, 0.52), (0.15, 0.58)], '#9a5a3a', n=10, cap_bot=True)   # water jar
        SB.obox((x - 1.0, y + (0.05 if y > -20 else -0.05), 2.3), (0.45, 0.01, 0.6), (0, 0, 0), '#b39a6a')                                           # hanging mat
    for k, (x, y) in enumerate(((-29.5, -19.0), (-23.0, -24.0), (-17.0, -18.6), (-25.5, -18.4))):   # brush piles
        for j in range(14):
            a = rs.uniform(0, 6.28)
            L_ = rs.uniform(0.8, 1.5)
            p0 = Vector((x + rs.uniform(-0.4, 0.4), y + rs.uniform(-0.3, 0.3), rs.uniform(0.05, 0.5)))
            p1 = p0 + Vector((math.cos(a) * L_, math.sin(a) * L_ * 0.6, rs.uniform(-0.1, 0.35)))
            col = rs.choice(('#7a8a52', '#8f8f58', '#9a8a56', '#8a7a4a', '#6f7f4a'))
            SB.poly([p0, p1, p1 + Vector((0, 0, 0.12)), p0 + Vector((0.1, 0.1, 0.25))], [(0, 1, 2, 3), (3, 2, 1, 0)], col)
    for k in range(6):                                       # flat bilao baskets of cut brush
        x, y = rs.uniform(-29.5, -17), rs.choice((rs.uniform(-23.8, -23.0), rs.uniform(-19.0, -18.3)))
        SB.cyl((x, y, 0.0), (x, y, 0.06), 0.38, 0.42, '#b89a62', n=12)
        for j in range(5):
            SB.ico((x + rs.uniform(-0.2, 0.2), y + rs.uniform(-0.2, 0.2), 0.1), 0.12, rs.choice(('#7a8a52', '#8f8f58')), sq=(1.3, 0.8, 0.4), seed=k * 9 + j)
    for k in range(3):                                       # deep baskets
        x, y = rs.uniform(-28, -19), rs.choice((-23.5, -18.6))
        SB.lathe((x, y, 0.0), [(0.0, 0.0), (0.2, 0.0), (0.27, 0.25), (0.3, 0.5), (0.28, 0.52)], '#a88a55', n=10, cap_bot=True)
    for k, (x, y) in enumerate(((-26.0, -17.4), (-24.6, -17.2), (-22.6, -26.0))):     # cut banana stumps
        SB.cyl((x, y, 0.0), (x, y, 0.55), 0.13, 0.12, '#7d8a52', n=8)
        SB.cyl((x, y, 0.55), (x, y, 0.56), 0.12, 0.12, '#e8e4c8', n=8)
    # the packed street, broom fans (arcs of fine scratches) and leaf litter ahead of the brooms
    SB.box(-31, -24.2, -0.05, -14, -17.8, 0.02, '#c9b089')
    strip_verts('ground_patches', lambda v: -33 < v.x < -12 and -26 < v.y < -16)
    SWEEP_AT = [(-26.5, -20.4), (-24.0, -22.2), (-21.5, -19.6), (-18.6, -21.8), (-14.6, -20.2)]
    for k, (x, y) in enumerate(SWEEP_AT):
        for j in range(3):                                    # the swept fans behind each sweeper (east of him)
            cx, cy = x + 0.6 + j * 0.9, y + rs.uniform(-0.3, 0.3)
            for i in range(11):
                a0 = math.radians(-60 + i * 12)
                rr0 = 0.6 + rs.uniform(-0.05, 0.05)
                pa = Vector((cx + rr0 * math.cos(a0) * 0.5, cy + rr0 * math.sin(a0), 0.009))
                pb = Vector((cx + (rr0 + 0.55) * math.cos(a0) * 0.5, cy + (rr0 + 0.55) * math.sin(a0), 0.009))
                n_ = Vector((-math.sin(a0), math.cos(a0) * 0.5, 0)).normalized() * 0.012
                SB.poly([pa - n_, pb - n_, pb + n_, pa + n_], [(0, 1, 2, 3)], '#e0cca6')
    for k in range(300):                                     # litter: thick ahead (west) of each broom, none behind
        x0, y0 = rs.choice(SWEEP_AT)
        x, y = x0 - rs.uniform(0.3, 3.0), y0 + rs.uniform(-1.6, 1.6)
        a = rs.uniform(0, 6.28)
        s_ = rs.uniform(0.05, 0.12)
        SB.poly([(x, y, 0.012), (x + s_ * math.cos(a), y + s_ * math.sin(a), 0.012), (x + s_ * 0.6 * math.cos(a + 1.2), y + s_ * 0.6 * math.sin(a + 1.2), 0.014)],
                [(0, 1, 2)], rs.choice(('#8a7a4a', '#9a8a56', '#6f7f4a', '#a8935e', '#7a6a42')))
    SB.build('sweep_street')

# ===================================================================================================== the day after
if EMPTY:
    rb = random.Random(929)
    # the town round the square burned: black stilts (some leaning), fallen roof frames, ash mounds; 6-8 thin smoke threads
    # (all leaning downwind, north-west), 2 ember glows
    remove_ob('town_1901')
    remove_ob('huts_tables')
    # r2: every red tile / brick material burned to soot (by colour: round 1 missed materials look.finish had re-linked)
    _sooted = []
    for m_ in list(bpy.data.materials):
        if not m_.use_nodes or 'sprite' in m_.node_tree.nodes:
            continue
        bsd = m_.node_tree.nodes.get('Principled BSDF')
        if not bsd:
            continue
        rgbn = next((n_ for n_ in m_.node_tree.nodes if n_.type == 'RGB'), None)
        c_ = rgbn.outputs[0].default_value if rgbn else bsd.inputs['Base Color'].default_value
        if not (c_[0] > 1.7 * c_[1] and c_[0] > 0.12):
            continue
        _sooted.append(m_.name)
        if not bsd.inputs['Base Color'].links:
            bsd.inputs['Base Color'].default_value = (c_[0] * 0.12, c_[1] * 0.14, c_[2] * 0.16, 1)
        else:
            mx_ = m_.node_tree.nodes.new('ShaderNodeMixRGB')
            mx_.blend_type, mx_.inputs['Fac'].default_value = 'MULTIPLY', 1.0
            mx_.inputs['Color2'].default_value = (0.13, 0.12, 0.12, 1)
            m_.node_tree.links.new(bsd.inputs['Base Color'].links[0].from_socket, mx_.inputs['Color1'])
            m_.node_tree.links.new(mx_.outputs[0], bsd.inputs['Base Color'])
    print('CH10 sooted materials', _sooted, flush=True)
    _char = mat('#2e2a27')                                   # (and, by slot, on the church and convent meshes: the node route
    for ob_ in bpy.data.objects:                             #  left the convent roof maroon in the r2 preview)
        if ob_.type != 'MESH' or not (ob_.name.startswith('church') or ob_.name.startswith('convent')):
            continue
        for i_, m_ in enumerate(ob_.data.materials):
            nm_ = (m_.name if m_ else '').split('.')[0]
            if len(nm_) == 7 and nm_.startswith('#'):
                r_, g_, b_ = (int(nm_[j:j + 2], 16) for j in (1, 3, 5))
                if r_ > 1.3 * g_ and r_ > 90:
                    ob_.data.materials[i_] = _char
    BT = KB()
    SPOTS = [(x, y) for x, y in placed] + [(x, y) for x, y, *_ in HUTS] + [(-18.5, -18.0), (-14.5, -15.5), (-17.0, -12.0), (-12.5, -10.0)]
    for k, (x, y) in enumerate(SPOTS):
        w, d_ = rb.uniform(3.2, 4.8), rb.uniform(3.4, 5.0)
        yaw = rb.uniform(0, 6.28)
        Rm = Matrix.Rotation(yaw, 3, 'Z')
        T_ = lambda px, py, pz: Vector((x, y, 0)) + Rm @ Vector((px, py, pz))
        BT.ico(tuple(T_(0, 0, 0.0)), 1.0, rb.choice(('#77736c', '#5a5650', '#6a665f')), sq=(w * 0.55, d_ * 0.55, rb.uniform(0.18, 0.4)), seed=k, jit=0.25)
        for i in range(3):
            for j in range(3):
                if rb.random() < 0.3:
                    continue
                b = T_(-w / 2 + w * i / 2, -d_ / 2 + d_ * j / 2, 0)
                h_ = rb.uniform(0.6, 2.2)
                lean = Vector((rb.uniform(-0.35, 0.35), rb.uniform(-0.35, 0.35), 0)) if rb.random() < 0.35 else Vector((0, 0, 0))
                BT.cyl(b, b + Vector((0, 0, h_)) + lean * h_, 0.085, 0.06, rb.choice(('#1e1b19', '#2b2724', '#24201d')), n=5)
        for j in range(rb.randint(2, 4)):                    # fallen roof frame members
            a = T_(rb.uniform(-w / 2, w / 2), rb.uniform(-d_ / 2, d_ / 2), rb.uniform(0.1, 0.4))
            b = a + Vector((rb.uniform(-2.5, 2.5), rb.uniform(-2.5, 2.5), rb.uniform(0.3, 1.5)))
            BT.beam(a, b, 0.09, 0.09, '#24201d')
    BT.build('burned_town')
    near_sq = sorted(SPOTS, key=lambda p: (Vector(p) - Vector((-5, 0))).length)
    for k, (x, y) in enumerate(near_sq[:8]):
        smoke_later(f'burn_smoke{k}', (x + rb.uniform(-1, 1), y + rb.uniform(-1, 1), 0.3), rb.uniform(5, 9), lean=(-0.8, 0.6), w0=0.3, w1=2.4,
                       col='#3e3a37', alpha=0.6, n=8, seed=k, rise=0.45, sway=0.5)   # (r2: darker, lower, drifting)
    for k, (x, y) in enumerate(near_sq[1:3]):
        em = KB()
        em.ico((0, 0, 0), 0.18, '#ff7a2a', sq=(1.5, 1.2, 0.4))
        eo = em.build(f'ember{k}')
        eo.data.materials[0] = k_emit_mat(f'ember_m{k}', '#ff6a1a', 2.0)
        eo.location = (x, y, 0.25)
        fkeys(eo.data.materials[0].node_tree, 'nodes["Emission"].inputs[1].default_value', 0,
              [1.2 + 1.4 * max(0.0, math.sin(2 * math.pi * f / FPS / (2.2 + k) + k)) ** 3 for f in range(0, NK, 2)], frames=list(range(0, NK, 2)))
    # the church: soot from the door arch, both windows, the round window and the eaves; the ridge broken; the door a hole
    if 'streak_mat' in globals():
        SR = streak_mat('soot_facade')

        def soot_q(name, y0, y1, z0, z1):
            x = FX0 - 0.08
            me = bpy.data.meshes.new(name)
            me.from_pydata([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for i, l in enumerate(me.loops):
                uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
            me.materials.append(SR)
            ob = bpy.data.objects.new(name, me)
            sc.collection.objects.link(ob)
        soot_q('soot_door', -2.0, 2.0, 3.6, 9.5)
        for s_ in (-1, 1):
            soot_q(f'soot_win{s_}', s_ * 4.0 - 0.9, s_ * 4.0 + 0.9, 6.3, 9.8)
        soot_q('soot_rose', -1.1, 1.1, 6.6, 11.0)
        soot_q('soot_eave', -NY - 0.4, NY + 0.4, NH - 1.2, NH + 2.6)
        # r2: the soot doubled and broad dark fans over every opening (it read faint in round 1)
        SR2 = streak_mat('soot_facade2')
        SR = SR2
        soot_q('soot_door2', -1.8, 1.8, 3.4, 8.0)
        for s_ in (-1, 1):
            soot_q(f'soot_win2{s_}', s_ * 4.0 - 0.8, s_ * 4.0 + 0.8, 6.2, 9.0)
        soot_q('soot_rose2', -1.0, 1.0, 6.8, 10.4)
        fm_ = k_soft_mat('soot_fan', '#151210', alpha=0.75, edge=0.85, noise=0.55)
        for nm_, yc, zc, w_, h_ in (('door', 0.0, 4.9, 3.6, 3.8), ('winL', -4.0, 7.3, 1.9, 2.6), ('winR', 4.0, 7.3, 1.9, 2.6), ('rose', 0.0, 7.6, 2.0, 2.4)):
            fo = k_plane(f'sootfan_{nm_}', w_, h_, fm_)
            fo.location = (FX0 - 0.1, yc, zc)
            fo.rotation_euler = (0, 0, math.pi / 2)
    DK = KB()
    door = [(-1.3, 0.0), (1.3, 0.0)] + [(1.3 * math.cos(math.pi * k / 10), 3.0 + 1.3 * math.sin(math.pi * k / 10)) for k in range(11)]
    DK.poly([(FX0 - 0.09, y, z) for y, z in door], [tuple(range(len(door)))[::-1], tuple(range(len(door)))], '#0e0c0b')
    for k, x in enumerate((27.0, 35.5)):                      # the broken ridge
        DK.poly([(x - 1.4, -1.2, NH + 3.2), (x + 1.6, -1.0, NH + 3.3), (x + 1.2, 0.0, NH + 4.45), (x - 1.0, 0.0, NH + 4.45)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#141210')
        DK.poly([(x - 1.0, 0.0, NH + 4.45), (x + 1.2, 0.0, NH + 4.45), (x + 1.5, 1.1, NH + 3.3), (x - 1.3, 1.2, NH + 3.2)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#141210')
        smoke_later(f'ridge_smoke{k}', (x, 0.0, NH + 4.0), 10.0, lean=(-0.3, 0.3), w0=0.4, w1=2.0, col='#77726c', alpha=0.38, n=6, seed=40 + k, rise=0.5)
    DK.build('church_burned')
    fl = bpy.data.objects.get('us_flag')
    if fl:                                                    # the flag still up, hanging, in the grey half-light
        fl.modifiers['wave'].height = 0.012
        for nd_ in fl.data.materials[0].node_tree.nodes:
            if nd_.type == 'BSDF_PRINCIPLED':
                nd_.inputs['Emission Strength'].default_value = 0.0
                nd_.inputs['Roughness'].default_value = 1.0
        loc_ = fl.location.copy()
        fl.matrix_world = Matrix.Translation(loc_) @ Matrix.Rotation(math.radians(-160), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(-1.25, 4, 'Z')

# ===================================================================================================== cameras + shots
FST = 2.8


def card_cam_init():
    pass


if CAM10 == 'arrive10':
    n = 127
    setcam(lambda f: (ease_path((78, -84, 52), (40, -44, 13), f, n, a0=2.2, a1=0.08), ease_path((-4, 0, 11), (-6, 1, 3), f, n, a0=2.2, a1=0.08), 28.0))
    FST = 8.0
    focus(lambda f: depth((-8.0, 1.0, 1.0), f))
    for c in CROWD10:
        Fig(f'held{len(CARDS10)}', 'bal_man', k_hold(c['cell'], c['mi']), (lambda f, p=c['p']: p), yaw=None, size=c['size'], tint=c['tint'])
        CARDS10.append(c)
    for k, (gp, cell, mi) in enumerate(((Vector((-20.62, 4.24, 0)), 'pe4', False), (Vector((-10.0, 2.05, 0)), 'pe1', False), (Vector((-24.8, -2.6, 0)), 'pe2', True))):
        Fig(f'guard{k}', US, k_hold(cell, mi), (lambda f, p=gp: p), yaw=None)
    # two palm crowns pass the lens left and right at local 95-127 (a soft wipe)
    PCB = KB()
    for s_ in (-1, 1):
        p, fw, rt, up = CARD_CAM(HD + 122)
        c = p + fw * 1.6 + rt * s_ * 3.4 + up * (-0.6)
        rp = random.Random(7 + s_)
        for k in range(11):
            a = 2 * math.pi * k / 11 + rp.uniform(-0.2, 0.2)
            L_ = rp.uniform(2.6, 3.4)
            d_ = Vector((math.cos(a), math.sin(a), 0))
            vs = []
            for i in range(7):
                s = i / 6
                w = 0.42 * math.sin(math.pi * min(1, s * 1.08)) + 0.03
                q = c + d_ * L_ * s + Vector((0, 0, L_ * (0.3 * s - 0.7 * s * s)))
                side = d_.cross(Vector((0, 0, 1)))
                vs += [q - side * w, q + Vector((0, 0, 0.05)), q + side * w]
            fs = [(i * 3, i * 3 + 3, i * 3 + 4, i * 3 + 1) for i in range(6)] + [(i * 3 + 1, i * 3 + 4, i * 3 + 5, i * 3 + 2) for i in range(6)]
            PCB.poly(vs, fs, rp.choice(('#5c7740', '#6b8646', '#53703b')))
        PCB.cyl(c - Vector((0, 0, 12.0)), c, 0.2, 0.16, '#8a7d6a', n=6)
    PCB.build('lens_palms')
    for k in range(3):
        gull(f'gull{k}', (20 + 15 * k, -20 + 12 * k), 9 + 3 * k, 9 + 2 * k, 16 + 3 * k, k * 2.1, dir_=(-1) ** k)

elif CAM10 == 'beach10':
    n = 169
    gz = lambda x: -0.02 - max(0.0, x - 64.0) * 0.058
    c0 = Vector((64.8, -40.0, gz(64.8) + 1.1))
    left = Vector((-0.94, 0.342, 0)) * 0.8 * 0.6
    S_P = Vector((69.3, -32.0, gz(69.3)))
    setcam(lambda f: (ease_path(c0, c0 + Vector((-0.94 * 0.8 * 0.55, 0.342 * 0.8 * 0.55, 0)), f, n, a0=0.9, a1=0.4),
                      ease_path(S_P + Vector((0.2, 0.0, 1.0)), S_P + Vector((0.0, 0.3, 1.0)), f, n, a0=0.9, a1=0.4), 50.0))
    focus(lambda f: depth(S_P + Vector((0, 0, 1.0)), f))
    FST = 4.0
    # the sentry at the tide line, facing the sea (profile: pe3), breath only; one weight shift
    Fig('sentry', US, k_hold('pe3', False), lambda f: S_P, yaw=None, sz=k_breath('sentry', 0.006),
        lean=lambda f: 0.6 * k_smooth((L10(f) - 70) / 14.0) - 0.6 * k_smooth((L10(f) - 120) / 18.0))
    # the second soldier 45 m up the beach walking away
    wp = k_line((68.6, 4.0, gz(68.6)), (68.6, 60.0, gz(68.6)), -60, 1.2)
    Fig('beachwalker', US, k_walk(US, kset(US)[1]['walk_away'], wp, False), wp, yaw=None)
    # hulls turned over on the sand, outrigger floats, paddles gone; the net drying on poles
    CB_ = KB()
    rb_ = random.Random(31)
    for k, (x, y, a) in enumerate(((65.6, -36.5, 70), (66.8, -33.0, 85), (63.6, -31.0, 60), (65.0, -27.0, 95), (66.3, -22.0, 80), (64.2, -18.0, 75))):
        z = gz(x)
        CB_.obox((x, y, z + 0.16), (0.3, 3.0, 0.17), (0, 0, a - 90), '#7a5e42')
        CB_.obox((x, y, z + 0.33), (0.2, 2.8, 0.04), (0, 0, a - 90), '#6a5038')
        if k % 2 == 0:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            off = Vector((-sa, ca, 0)) * 1.6
            CB_.obox((x + off.x, y + off.y, z + 0.06), (0.08, 2.4, 0.06), (0, 0, a - 90), '#c2a468')
            for j in (-1, 1):
                p = Vector((x, y, z + 0.38)) + Vector((ca, sa, 0)) * 1.0 * j
                CB_.cyl(p, p + off, 0.03, 0.03, '#c2a468', n=4)
    for k in range(4):                                       # net poles
        x, y = 66.0 + k * 0.1, -26.0 + k * 1.8
        CB_.cyl((x, y, gz(x) - 0.2), (x, y, gz(x) + 1.9), 0.035, 0.03, '#7a5e42', n=5)
    # r2: a banca drawn up on the sand right side up near the sentry (hull, outrigger floats on bamboo booms, a paddle-less
    # thwart), foam at the water's edge, and a line of footprints from the canoes to where he stands
    bx, by, ba = 67.9, -29.4, 72.0
    Rb = Matrix.Rotation(math.radians(ba - 90), 3, 'Z')
    Tb = lambda px, py, pz: tuple(Vector((bx, by, gz(bx))) + Rb @ Vector((px, py, pz)))
    for i in range(8):
        y0_, y1_ = -3.4 + i * 0.85, -3.4 + (i + 1) * 0.85
        w0_, w1_ = 0.36 * math.sin(math.pi * (i / 8) * 0.9 + 0.15), 0.36 * math.sin(math.pi * ((i + 1) / 8) * 0.9 + 0.15)
        for sg in (-1, 1):
            CB_.poly([Tb(sg * w0_, y0_, 0.42), Tb(sg * w1_, y1_, 0.42), Tb(sg * w1_ * 0.5, y1_, 0.05), Tb(sg * w0_ * 0.5, y0_, 0.05)], [(0, 1, 2, 3), (3, 2, 1, 0)],
                     '#6a5038' if sg < 0 else '#7d6248')
        CB_.poly([Tb(-w0_ * 0.92, y0_, 0.4), Tb(w0_ * 0.92, y0_, 0.4), Tb(w1_ * 0.92, y1_, 0.4), Tb(-w1_ * 0.92, y1_, 0.4)], [(0, 1, 2, 3)], '#3a2c20')
        CB_.poly([Tb(-w0_, y0_, 0.43), Tb(-w0_, y0_, 0.47), Tb(-w1_, y1_, 0.47), Tb(-w1_, y1_, 0.43)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#d8c8a0')   # a pale gunwale strip
    for j in (-1.2, 1.2):
        CB_.cyl(Tb(-1.8, j, 0.45), Tb(1.8, j, 0.45), 0.035, 0.035, '#c2a468', n=5)
    for sg in (-1, 1):
        CB_.obox(Tb(sg * 1.8, 0, 0.08), (0.07, 2.4, 0.07), (0, 0, ba - 90), '#b39458')
    CB_.obox(Tb(0, 0.6, 0.38), (0.34, 0.05, 0.03), (0, 0, ba - 90), '#5a4430')
    rf_ = random.Random(19)
    for k in range(26):                                      # footprints, pairs alternating, toward the sentry
        t = k / 25
        p_ = Vector((66.2, -35.5, 0)).lerp(Vector((69.1, -32.3, 0)), t)
        side = Vector((-0.74, 0.67, 0)) * (0.11 if k % 2 else -0.11)
        q_ = p_ + side
        a_ = math.atan2(3.2, 2.9)
        CB_.poly([(q_.x + 0.13 * math.cos(a_ + d) * (1 if i % 2 else 0.5), q_.y + 0.13 * math.sin(a_ + d) * (1 if i % 2 else 0.5), gz(q_.x) + 0.004)
                  for i, d in enumerate([j * 0.785 for j in range(8)])], [tuple(range(8))], '#b8a47c')
    CB_.build('beach_canoes')
    FO = KB()
    for k in range(40):                                      # foam along the water's edge (two bands), a little ragged
        y0_ = -60 + k * 2.6 + rf_.uniform(-0.6, 0.6)
        L_ = rf_.uniform(1.4, 2.8)
        x0_ = 69.65 + rf_.uniform(-0.15, 0.1)
        FO.poly([(x0_, y0_, -0.345), (x0_, y0_ + L_, -0.345), (x0_ + 0.35, y0_ + L_ - 0.2, -0.345), (x0_ + 0.3, y0_ + 0.2, -0.345)], [(0, 1, 2, 3)], '#eeeae0')
        x1_ = x0_ + rf_.uniform(1.2, 2.0)
        FO.poly([(x1_, y0_ + 0.5, -0.346), (x1_, y0_ + L_ * 0.7, -0.346), (x1_ + 0.16, y0_ + L_ * 0.7, -0.346), (x1_ + 0.16, y0_ + 0.5, -0.346)], [(0, 1, 2, 3)], '#dfe3dc')
    foam = FO.build('foam')
    fkeys(foam, 'location', 0, [0.22 * math.sin(2 * math.pi * f / FPS / 4.5) for f in range(NK)], interp='LINEAR', squeeze=False)
    nm_ = KB()
    for i in range(16):
        for j in range(6):
            y0, z0 = -26.0 + i * 5.4 / 16, 0.4 + j * 0.25
            nm_.poly([(66.1, y0, z0), (66.1, y0 + 0.33, z0), (66.1, y0 + 0.33, z0 + 0.015), (66.1, y0, z0 + 0.015)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#4a4840')
            nm_.poly([(66.1, y0, z0), (66.1, y0 + 0.012, z0), (66.1, y0 + 0.012, z0 + 0.25), (66.1, y0, z0 + 0.25)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#4a4840')
    net = nm_.build('fish_net')
    net.location.z = gz(66.0)
    wv = net.modifiers.new('wave', 'WAVE')
    wv.use_x, wv.use_y, wv.height, wv.width, wv.narrowness = False, True, 0.12, 2.0, 1.0
    fkeys(net, 'modifiers["wave"].time_offset', 0, [f * 0.8 for f in range(NK)], interp='LINEAR', squeeze=False)
    # the soft foreground: an outrigger float and its boom 0.8 m from the lens, lower left
    p, fw, rt, up = CARD_CAM(HD)
    fp = c0 + fw * 0.85 - rt * 0.42
    FG = KB()
    FG.obox((fp.x, fp.y, gz(fp.x) + 0.08), (0.07, 1.6, 0.07), (0, 0, math.degrees(math.atan2(fw.y, fw.x)) + 15), '#c2a468')
    FG.cyl((fp.x, fp.y, gz(fp.x) + 0.1), (fp.x + rt.x * 0.9, fp.y + rt.y * 0.9, gz(fp.x) + 0.42), 0.035, 0.035, '#b39458', n=5)
    FG.cyl((fp.x - fw.x * 0.5, fp.y - fw.y * 0.5, gz(fp.x) + 0.1), (fp.x - fw.x * 0.5 + rt.x * 0.9, fp.y - fw.y * 0.5 + rt.y * 0.9, gz(fp.x) + 0.42), 0.035, 0.035, '#b39458', n=5)
    FG.build('fg_float')
    # a gull's shadow crossing the sand at local 60-90
    gs = k_plane('gull_shadow', 0.7, 0.35, k_soft_mat('gullsh', '#3a3a40', alpha=0.45, edge=0.8))
    gs.rotation_euler = (math.pi / 2, 0, 0.4)
    gsp = [Vector((70.5, -33.0, 0)).lerp(Vector((64.0, -30.0, 0)), min(1, max(0, (L10(f) - 60) / 30.0))) for f in range(NK)]
    for i in range(3):
        fkeys(gs, 'location', i, [(v.x, v.y, gz(v.x) + 0.02)[i] for v in gsp], interp='LINEAR', squeeze=False)
    fkeys(gs, 'color', 3, [1.0 if 60 <= L10(f) <= 90 else 0.0 for f in range(NK)])
    for k in range(3):
        gull(f'gull{k}', (90 + 20 * k, -10 + 25 * k), 12, 10 + 2 * k, 14 + 4 * k, k * 1.7, dir_=(-1) ** k)

elif CAM10 == 'tents10':
    n = 193
    hd = Vector((math.cos(math.radians(-5)), math.sin(math.radians(-5)), 0))
    # r2: lifted to a standing man's eye (1.75 m), level-ish: the seated men fill the lower third (the flag goes off the top)
    B2Z = float(os.environ.get('B2_Z', '1.75'))
    PITCH_B2 = 30.0 * math.tan(math.radians(float(os.environ.get('B2_PITCH', '1.0'))))
    setcam(lambda f: (ease_path((-27.0, 3.6, B2Z), (-27.0, 2.4, B2Z), f, n, a0=0.5, a1=0.25),
                      ease_path(Vector((-27.0, 3.6, B2Z)) + hd * 30 + Vector((0, 0, PITCH_B2)), Vector((-27.0, 2.4, B2Z)) + hd * 30 + Vector((0, 0, PITCH_B2)), f, n, a0=0.5, a1=0.25), 35.0))
    G1P = Vector((-20.62, 4.24, 0))
    row3 = Vector((-19.2, 3.0, 0.7))

    def foc(f):
        u = k_smooth((L10(f) - 110) / 30.0)
        a, b = depth(G1P + Vector((0, 0, 1.4)), f), depth(row3, f)
        return math.exp(math.log(a) * (1 - u) + math.log(b) * u)
    focus(foc)
    FST = 2.8
    mid = HD + n // 2
    YAW_MID = lambda p: math.atan2(CARD_CAM(mid)[0].y - p.y, CARD_CAM(mid)[0].x - p.x) + math.pi / 2
    fronts = sorted([c for c in CROWD10 if c['cell'] in ('pb1', 'pb2', 'pb3') and 11.0 < c['d'] < 14.0], key=lambda c: c['d'])
    act = {}
    if len(fronts) >= 3:
        act[id(fronts[0])] = [(-999, 'pb1', fronts[0]['mi']), (HD + 60, 'pb2', fronts[0]['mi']), (HD + 130, 'pb1', fronts[0]['mi'])]
        act[id(fronts[1])] = [(-999, 'pb1', fronts[1]['mi']), (HD + 96, 'pb2', fronts[1]['mi']), (HD + 160, 'pb1', fronts[1]['mi'])]
        lefty = min(fronts[2:], key=lambda c: -c['p'].y)
        act[id(lefty)] = [(-999, 'pb2', lefty['mi']), (HD + 150, 'pb3', lefty['mi'])]
    breathers = set(id(c) for c in R10.sample(CROWD10, 6))
    for i, c in enumerate(CROWD10):
        cells = k_steps(act[id(c)], xf=3) if id(c) in act else k_hold(c['cell'], c['mi'])
        sz = k_breath(f'h{i}', 0.0035 / 0.9) if id(c) in breathers else None
        Fig(f'held{i}', 'bal_man', cells, (lambda f, p=c['p']: p), yaw=YAW_MID(c['p']), size=c['size'], tint=c['tint'], sz=sz)
    # guards: G1 back three-quarters (pe4) sharp; G2 facing us between the tents, one weight shift at 84 (pe1 > pe6)
    Fig('G1', US, k_hold('pe4', False), lambda f: G1P, yaw=YAW_MID(G1P), sz=k_breath('G1', 0.004))
    G2P = Vector((-10.0, 2.05, 0))
    Fig('G2', US, k_steps([(-999, 'pe1', False), (HD + 84, 'pe6', False)], xf=3), lambda f: G2P, yaw=YAW_MID(G2P))
    # the soft foreground: two locked seated cards (pb6 exits left with the truck; pb5 enters lower right at 120)
    p0, fw0, rt0, up0 = CARD_CAM(HD)
    F1 = p0 + fw0 * 2.5 + rt0 * 0.3
    F1.z = 0.0
    Fig('fg_pb6', 'bal_man', k_hold('pb6', False), lambda f: F1, yaw=YAW_MID(F1), tint=(0.95, 0.94, 0.92))
    p1, fw1, rt1, up1 = CARD_CAM(HD + 150)
    F2 = p1 + fw1 * 2.6 + rt1 * 1.4
    F2.z = 0.0
    Fig('fg_pb5', 'bal_man', k_hold('pb5', True), lambda f: F2, yaw=YAW_MID(F2), tint=(0.97, 0.95, 0.9))
    # one unarmed soldier walking far behind, tribunal to huts
    wp = k_line((-2.0, 16.0, 0), (-30.0, -2.0, 0), HD - 40, 1.3)
    Fig('farwalker', US, k_walk(US, kset(US)[1]['walk_side'], wp, True), wp, yaw=None)
    # the canvas breathes: a slow 2 cm swell
    tb_ = bpy.data.objects.get('sibley_tents')
    if tb_:
        fkeys(tb_, 'scale', 0, [1.0 + 0.004 * math.sin(2 * math.pi * f / FPS / 3.1) for f in range(0, NK, 2)], frames=list(range(0, NK, 2)))
    # report the composition at the mid frame (spec 3 B2)
    m_ = HD + n // 2
    print('CH10 B2 mid: T1 x', [round(proj(T1 + Vector((0, s_ * TENT_R, 0.5)), m_)[0], 3) for s_ in (1, -1)],
          'T2 x', [round(proj(T2 + Vector((0, s_ * TENT_R, 0.5)), m_)[0], 3) for s_ in (1, -1)],
          'flagpole x', round(proj((FPX, FPY, 6.0), m_)[0], 3), 'flag y', round(proj((FPX, FPY, FPH), m_)[1], 3),
          'belfry x', round(proj((TCX, TCY, BF + 2), m_)[0], 3), 'G1 x', round(proj(G1P, m_)[0], 3), 'G2 x', round(proj(G2P, m_)[0], 3), flush=True)

elif CAM10 == 'sweep10':
    n = 146
    c0 = Vector((-32.5, -21.6, 1.6))
    setcam(lambda f: (ease_path(c0, c0 + Vector((0.5, 0, 0)), f, n, a0=0.6, a1=0.35), ease_path(c0 + Vector((6.0, 1.15, -0.55)), c0 + Vector((6.5, 1.15, -0.55)), f, n, a0=0.6, a1=0.35), 50.0))
    FST = 2.8
    # sweepers: (position, group cells (a cycle: reach, mid, follow) or one cell, mirror, stroke frames, phase, tip side)
    SW = [dict(p=(-26.5, -20.4), cyc=['pd1', 'pd2', 'pd3'], mi=True, per=22, ph=0),
          dict(p=(-24.0, -19.0), cyc=['pe1', 'pe2'], mi=True, per=26, ph=9),          # (r2: every sweeper changes drawing
          dict(p=(-21.5, -19.6), cyc=['pd1', 'pd2', 'pd3'], mi=False, per=20, ph=4),  #  through the stroke: pd / pe / pf)
          dict(p=(-18.6, -21.8), cyc=['pf1', 'pf2', 'pf3'], mi=True, per=24, ph=15),
          dict(p=(-14.6, -20.2), cyc=['pe1', 'pe2'], mi=False, per=28, ph=6)]
    TIP = {'pa1': (390, 610), 'pa2': (501, 560), 'pa3': (450, 527), 'pd1': (0, 581), 'pd2': (357, 622), 'pd3': (1, 629),
           'pe1': (461, 609), 'pe2': (388, 600), 'pf1': (458, 542), 'pf2': (396, 588), 'pf3': (0, 613)}
    focus(lambda f: depth(Vector((-26.5, -20.4, 1.0)), f))
    puffs, leaves_ev = [], []
    for i, s in enumerate(SW):
        rq = random.Random(i * 7)
        pauses = set()
        k_ = 0
        while k_ < 40:
            k_ += rq.choice((3, 4))
            pauses.add(k_)

        def stroke(f, s=s, pauses=pauses, rq=rq):
            """(stroke index, u in the stroke 0..1, active) on twos, with pauses of 10-16 frames every 3-4 strokes"""
            fq = f - f % 2
            t = fq + s['ph'] + 1000
            idx, acc = 0, 0
            while True:
                L_ = s['per'] + (13 if idx in pauses else 0)
                if acc + L_ > t:
                    u = (t - acc) / s['per']
                    return idx, min(u, 1.0), u <= 1.0
                acc += L_
                idx += 1

        def cells_fn(f, s=s, stroke=stroke):
            idx, u, act_ = stroke(f)
            cy = s['cyc']
            if len(cy) == 1 or not act_:
                return [(cy[0], s['mi'], 1.0)]
            k = min(len(cy) - 1, int(u / (6.0 / s['per']) * (len(cy) - 1) + 0.5)) if u < 6.0 / s['per'] else max(0, len(cy) - 1 - int((u - 6.0 / s['per']) / (1 - 6.0 / s['per']) * len(cy)))
            return [(cy[k], s['mi'], 1.0)]

        def lean_fn(f, s=s, stroke=stroke):
            idx, u, act_ = stroke(f)
            if not act_:
                return 0.0
            o = 6.0 / s['per']
            sgn = -1.0 if s['mi'] else 1.0
            if s['cyc'][0] in ('pd1',):
                sgn = 1.0 if s['mi'] else -1.0
            return sgn * 3.0 * (k_smooth(u / o) if u < o else 1.0 - k_smooth((u - o) / (1 - o)))

        def bob_fn(f, s=s, stroke=stroke):
            idx, u, act_ = stroke(f)
            o = 6.0 / s['per']
            return -0.015 * math.exp(-((u - o) / 0.12) ** 2) if act_ else 0.0
        P_ = Vector((s['p'][0], s['p'][1], 0.0))
        fig = Fig(f'sweeper{i}', 'bal_man', cells_fn, (lambda f, P_=P_: P_), yaw=None, lean=lean_fn, bob=bob_fn, tint=(0.98, 0.96, 0.93))
        last = None
        for f in range(NK):
            idx, u, act_ = stroke(f)
            if act_ and u >= 6.0 / s['per'] and (last is None or idx != last):
                last = idx
                c_ = fig.show[f][0][0]
                tp = fig.world(f, c_, *TIP.get(c_, TIP['pa1']))
                tp.z = 0.05
                puffs.append((f, tp))
                leaves_ev.append((f, tp, (tp - P_).to_2d().normalized().to_3d() if (tp - P_).length > 0.05 else Vector((1, 0, 0))))
    k_puffs('sweep_dust', puffs, col='#dcc9a2', alpha=0.4, r0=0.06, r1=0.32, life=10, drift=(-0.35, 0.05, 0.1))
    # leaves jumping 0.3-0.5 m along the stroke and settling
    LV = []
    rl = random.Random(5)
    for j in range(120):
        lb = KB()
        lb.poly([(0, 0, 0), (0.08, 0, 0), (0.04, 0.05, 0.005)], [(0, 1, 2), (2, 1, 0)], rl.choice(('#8a7a4a', '#9a8a56', '#6f7f4a')))
        LV.append(dict(ob=lb.build(f'leaf{j}'), X=[0.0] * NK, Y=[0.0] * NK, Z=[-20.0] * NK, R=[0.0] * NK))
    slot = 0
    for f0, tp, d_ in leaves_ev:
        for j in range(rl.randint(4, 6)):
            L_ = LV[slot % len(LV)]
            slot += 1
            st = tp + Vector((rl.uniform(-0.1, 0.1), rl.uniform(-0.1, 0.1), 0.0))
            dist = rl.uniform(0.3, 0.5)
            dd = (d_ + Vector((rl.uniform(-0.4, 0.4), rl.uniform(-0.4, 0.4), 0))).normalized()
            r0 = rl.uniform(0, 6.28)
            for k in range(0, NK - f0):
                f = f0 + k
                u = min(1.0, k / 9.0)
                q = st + dd * dist * (1 - (1 - u) ** 2)
                L_['X'][f], L_['Y'][f] = q.x, q.y
                L_['Z'][f] = 0.012 + 0.18 * math.sin(math.pi * u)
                L_['R'][f] = r0 + 0.4 * min(k, 9)
    for L_ in LV:
        for i_, k_n in enumerate(('X', 'Y', 'Z')):
            fkeys(L_['ob'], 'location', i_, L_[k_n], interp='LINEAR', squeeze=False)
        fkeys(L_['ob'], 'rotation_euler', 2, L_['R'], interp='LINEAR', squeeze=False)
    # the watching soldier: the soft foreground at the left (pl1: hands on hips, rifle slung), and a second in a house's shade
    p0, fw0, rt0, up0 = CARD_CAM(HD)
    W1 = p0 + fw0 * 2.2 - rt0 * 0.78
    W1.z = 0.0
    Fig('watcher', US, k_hold('pl1', True), lambda f: W1, yaw=math.atan2(p0.y - W1.y, p0.x - W1.x) + math.pi / 2, sz=k_breath('watcher', 0.004))
    W2 = Vector((-17.2, -17.0, 0.0))
    Fig('soldier2', US, k_hold('pe2', True), lambda f: W2, yaw=None, sz=k_breath('soldier2', 0.004))
    # a hen walking out from under a house at local 40-110
    hn = KB()
    hn.ico((0, 0, 0.16), 0.11, '#a8562e', sq=(0.75, 1.25, 0.9))
    hn.cyl((0, -0.12, 0.2), (0, -0.2, 0.32), 0.04, 0.015, '#3a302a', n=4)
    hen = hn.build('hen')
    hh = KB()
    hh.ico((0, 0, 0), 0.05, '#b04a2a', sq=(0.8, 1.1, 1.0))
    hh.cyl((0, 0.05, 0), (0, 0.09, -0.01), 0.015, 0.0, '#d8b04a', n=4)
    hhd = hh.build('hen_head', parent=hen)
    hhd.location = (0, 0.13, 0.3)
    hp_ = lambda f: Vector((-20.6, -17.3, 0)).lerp(Vector((-19.4, -19.3, 0)), min(1.0, max(0.0, (L10(f) - 40) / 70.0)))
    for i in range(3):
        fkeys(hen, 'location', i, [hp_(f)[i] for f in range(NK)], interp='LINEAR', squeeze=False)
    hen.rotation_euler[2] = math.atan2(-2.0, 1.2) - math.pi / 2
    fkeys(hhd, 'location', 1, [0.13 + 0.05 * (1 if (f // 4) % 2 else 0) for f in range(NK)])
    print('CH10 B3 sweepers x:', [round(proj((s['p'][0], s['p'][1], 0.9), HD + n // 2)[0], 3) for s in SW], 'puffs', len(puffs), flush=True)

elif CAM10 == 'breakfast10':
    n = 300
    d_ = (BK_AIM - BK_CAM).normalized()
    setcam(lambda f: (ease_path(BK_CAM - d_ * 0.30, BK_CAM + d_ * 0.42, f, n, a0=0.5, a1=0.25), BK_AIM, 50.0))
    FST = 2.8
    cam.data.dof.focus_object = aim

elif CAM10 == 'forest10':
    n = 59
    c0 = Vector((-41.0, -33.0, 4.2))
    hd = Vector((math.cos(math.radians(157.5)), math.sin(math.radians(157.5)), 0))
    rt_ = hd.cross(Vector((0, 0, 1)))
    A0 = c0 + hd * 150 + Vector((0, 0, -1.2))
    setcam(lambda f: (c0, A0 + rt_ * (0.26 * (L10(f) / 59.0)), 85.0))
    FST = 11.0
    focus(lambda f: 140.0)
    # the forest edge: the trees fill the left and the background, the cleared ground across the right
    def _corr(v):
        q = (v - c0).to_2d()
        u_, w_ = q.dot(hd.to_2d()), q.dot(rt_.to_2d())
        return 0 < u_ < 120 and abs(w_) < 0.35 * u_ + 6
    for nm_ in ('canopy0', 'canopy1', 'canopy2', 'canopy3', 'trunks', 'palms', 'town_1901'):
        strip_verts(nm_, _corr)
    # r2: a forest with depth. The edge runs away from the lens just right of centre (forest left, the clearing right);
    # near trees at the left edge, varied crowns (broadleaf clumps in five greens, tall emergents with flat crowns, palms,
    # bamboo), the far wall lower and bluer; the clearing lit (a warm sunlit band, stumps, grass); layered mist
    FT = KB()
    FB = KB()                                                # the far wall (bluer)
    rf = random.Random(55)
    GREENS = ('#3f5230', '#4a5d35', '#384a2b', '#52643a', '#5e6e3c', '#2f4026', '#6a7a44')

    def edge_v(u):
        return -0.035 * u + 1.5 * math.sin(u * 0.07) + 2.0 * math.sin(u * 0.023 + 1.0)

    def ftree(mb, p, u, rf, far=False):
        kind = rf.random()
        g = rf.choice(GREENS) if not far else rf.choice(('#56685a', '#5e7062', '#4f6253'))
        if kind < 0.14 and not far:                          # a palm
            h = rf.uniform(11, 16)
            top = p + Vector((rf.uniform(-1, 1), rf.uniform(-1, 1), h))
            mb.cyl(p, top, 0.22, 0.16, '#6a5e50', n=5)
            for j in range(9):
                a = 6.283 * j / 9 + rf.uniform(-0.2, 0.2)
                d_ = Vector((math.cos(a), math.sin(a), 0))
                L_ = rf.uniform(3.0, 4.2)
                mb.poly([top, top + d_ * L_ * 0.5 + Vector((0, 0, 0.5)) + d_.cross(Vector((0, 0, 1))) * 0.5, top + d_ * L_ + Vector((0, 0, -1.6)),
                         top + d_ * L_ * 0.5 + Vector((0, 0, 0.5)) - d_.cross(Vector((0, 0, 1))) * 0.5], [(0, 1, 2, 3), (3, 2, 1, 0)], rf.choice(('#4f6a38', '#5c7740', '#465f33')))
        elif kind < 0.3:                                     # a tall emergent with a flat spreading crown
            h = rf.uniform(18, 26)
            mb.cyl(p, p + Vector((0, 0, h * 0.82)), 0.35, 0.22, '#5a4e42' if not far else '#5f665c', n=5)
            mb.ico(tuple(p + Vector((0, 0, h * 0.86))), 1.0, g, sq=(rf.uniform(5, 7), rf.uniform(5, 7), rf.uniform(1.6, 2.4)), seed=int(u * 13) % 9999, jit=0.25)
        elif kind < 0.38 and not far:                         # a bamboo clump
            for j in range(9):
                b_ = p + Vector((rf.uniform(-1, 1), rf.uniform(-1, 1), 0))
                tip = b_ + Vector((rf.uniform(-2, 2), rf.uniform(-2, 2), rf.uniform(8, 12)))
                mb.cyl(b_, tip, 0.07, 0.04, '#8a9a52', n=4)
                mb.ico(tuple(tip - Vector((0, 0, 1.0))), 1.0, '#6f8a46', sq=(1.6, 1.6, 2.2), seed=j + int(u), jit=0.3)
        else:                                                # a broadleaf: 2-4 crown clumps of its own size
            h = rf.uniform(8, 16)
            s_ = rf.uniform(2.2, 4.2)
            mb.cyl(p, p + Vector((0, 0, h * 0.55)), 0.22 * s_ / 3, 0.14, '#4a3f33' if not far else '#5f665c', n=5)
            for j in range(rf.randint(2, 4)):
                mb.ico(tuple(p + Vector((rf.uniform(-1.2, 1.2), rf.uniform(-1.2, 1.2), h * rf.uniform(0.6, 0.9)))), 1.0, g,
                       sq=(s_ * rf.uniform(0.7, 1.2), s_ * rf.uniform(0.7, 1.2), s_ * rf.uniform(0.6, 0.95)), seed=int(u * 7 + j) % 9999, jit=0.22)
    for k in range(1100):
        u = rf.uniform(38, 260)
        v = rf.uniform(-40, 70)
        if v < edge_v(u):
            continue
        if u < 120 and v < 0.17 * u:                         # near the lens: only the trees that stand at the left edge
            continue
        p = c0 + hd * u - rt_ * v
        p.z = 0.0
        ftree(FT, p, u, rf)
        if v < edge_v(u) + 6 and rf.random() < 0.7:          # the thicket along the edge
            FT.ico(tuple(p - rt_ * rf.uniform(-3, 1) + Vector((0, 0, 1.0))), 1.0, rf.choice(('#4f6338', '#5d703f', '#3f5230')), sq=(2.4, 2.4, 1.5), seed=7000 + k, jit=0.3)
    for k in range(500):                                     # the far wall across the back, lower and bluer
        u = rf.uniform(270, 420)
        v = rf.uniform(-90, 90)
        p = c0 + hd * u - rt_ * v
        p.z = 0.0
        ftree(FB, p, u, rf, far=True)
    FT.build('forest_edge')
    FB.build('forest_far')
    # the clearing: a warm sunlit band of grass and bare earth, stumps of cut trees, tufts
    CL = KB()
    for k in range(40):
        u = rf.uniform(40, 250)
        v = rf.uniform(-45, edge_v(u) - 2)
        p = c0 + hd * u - rt_ * v
        r_ = rf.uniform(3, 9)
        CL.poly([(p.x + r_ * math.cos(a) * rf.uniform(0.6, 1.2), p.y + r_ * math.sin(a) * rf.uniform(0.4, 0.9), 0.02) for a in [i * 0.9 for i in range(7)]],
                [tuple(range(7))], rf.choice(('#b8a86a', '#c4b070', '#a89a5c', '#9a8a54')))
    for k in range(60):
        u = rf.uniform(30, 220)
        v = rf.uniform(-40, edge_v(u) - 1)
        p = c0 + hd * u - rt_ * v
        CL.cyl((p.x, p.y, 0), (p.x, p.y, rf.uniform(0.3, 0.7)), 0.25, 0.22, '#6a5a44', n=6)
        CL.cyl((p.x, p.y, 0.7), (p.x, p.y, 0.71), 0.22, 0.22, '#c9b08a', n=6)
    CL.build('clearing')
    # the dark foreground frond at the right edge, 1.3 m from the lens (fully soft)
    FR = KB()
    q = c0 + hd * 1.3 + rt_ * 0.42 + Vector((0, 0, 0.18))
    dq = (hd * 0.5 + rt_ * 0.8 + Vector((0, 0, -0.35))).normalized()
    for i in range(10):
        s0, s1 = i / 10, (i + 1) / 10
        a_, b_ = q + dq * 1.6 * s0, q + dq * 1.6 * s1
        side = dq.cross(Vector((0, 0, 1))).normalized()
        w_ = 0.06 + 0.22 * math.sin(math.pi * min(1, s0 * 1.1))
        for sg in (-1, 1):
            FR.poly([a_, b_, b_ + side * sg * w_ + Vector((0, 0, -0.08)), a_ + side * sg * w_ * 0.9 + Vector((0, 0, -0.08))], [(0, 1, 2, 3), (3, 2, 1, 0)], '#1f2a18')
    FR.build('fg_frond')
    # the soft foreground: a thatched ridge and a bamboo finial across the bottom fifth, 1.5 m from the lens
    RG = KB()
    q = c0 + hd * 1.5 + Vector((0, 0, -0.2))
    for j in range(6):
        a_ = q - rt_ * 3.0 + Vector((0, 0, -0.06 * j)) - hd * 0.12 * j
        b_ = q + rt_ * 3.0 + Vector((0, 0, -0.06 * j)) - hd * 0.12 * j
        RG.poly([a_, b_, b_ - hd * 0.5 + Vector((0, 0, -0.3)), a_ - hd * 0.5 + Vector((0, 0, -0.3))], [(0, 1, 2, 3), (3, 2, 1, 0)], ('#b49a62', '#a88f58', '#c2a96f')[j % 3])
    RG.cyl(q + rt_ * 0.6, q + rt_ * 0.6 + Vector((0, 0, 0.55)), 0.04, 0.03, '#c2a468', n=5)
    RG.build('fg_ridge')
    # the runners: 14 bal_man pc cards from behind the thicket, left to right and a little toward us, 5 m/s, on twos
    RUN = []
    rr_ = random.Random(77)
    for g, (f0, nn) in enumerate(((8, 5), (20, 6), (31, 3))):
        for j in range(nn):
            u = rr_.uniform(140, 156)
            v = edge_v(u) + rr_.uniform(1.5, 4.0)
            st = c0 + hd * u - rt_ * v
            st.z = 0.0
            dirr = (rt_ * 0.95 - hd * 0.3).normalized()
            t0 = HD + f0 + rr_.randint(2, 5) + j
            path = (lambda f, st=st, t0=t0, dirr=dirr, sp=rr_.uniform(4.6, 5.4): st + dirr * max(-4.0, (f - t0) / FPS * sp) if f >= t0 else st - dirr * 4.0 + dirr * 0.0)

            def cells_r(f, t0=t0, ph=rr_.uniform(0, 1)):
                if f < t0:
                    return [('pc1', False, 0.0)]
                k = int(((f - f % 2) - t0) / 4 + ph * 3) % 3
                return [(('pc1', 'pc2', 'pc3')[k], False, 1.0)]
            RUN.append(Fig(f'runner{g}_{j}', 'bal_man', cells_r, lambda f, path=path, t0=t0, st=st, dirr=dirr: st + dirr * max(0.0, (f - t0) / FPS * 5.0), yaw=None,
                           size=rr_.uniform(0.95, 1.05), tint=(0.85, 0.83, 0.8)))
    # mist sheets drifting right, birds off the tree line
    mm = k_soft_mat('mist', '#f2dcc0', alpha=0.24, edge=0.92, noise=0.65)
    for k, (u, z, w_, h_, sp) in enumerate(((55, 1.0, 50, 4.0, 0.10), (95, 1.6, 80, 6.0, 0.07), (140, 2.4, 110, 8.0, 0.05), (205, 4.0, 160, 12.0, 0.035))):
        ob = k_plane(f'mist{k}', w_, h_, mm)
        base = c0 + hd * u + Vector((0, 0, -c0.z + z))
        for i in range(3):
            fkeys(ob, 'location', i, [(base + rt_ * (-6 + sp * f))[i] for f in range(NK)], interp='LINEAR', squeeze=False)
        ob.rotation_euler[2] = math.atan2(hd.y, hd.x) + math.pi / 2 + math.pi
    for k in range(6):
        b0 = c0 + hd * rr_.uniform(150, 175) - rt_ * rr_.uniform(-25, 4) + Vector((0, 0, 12))
        gull(f'tbird{k}', (b0.x, b0.y), 3 + k, 3.5 + 0.4 * k, 14 + k * 1.5, k, col='#2e2b28', span=0.55, dir_=(-1) ** k)
    print('CH10 B5 runners at the last frame (px tall at full HD, distance):',
          [(round((proj(R_.top(HD + 58), HD + 58)[1] - proj(R_.M[HD + 58].to_translation(), HD + 58)[1]) * 1080), round((R_.M[HD + 58].to_translation() - c0).length)) for R_ in RUN[:4]], flush=True)

elif CAM10 == 'after10':
    n = 108
    c0 = Vector((-21.0, 3.0, 1.8))
    DOOR = Vector((19.0, 0.0, 2.0))
    setcam(lambda f: (ease_path(c0, c0 + (DOOR - c0).to_2d().normalized().to_3d() * 1.6, f, n, a0=0.6, a1=0.5), DOOR + Vector((0, 0, 4.0)), 28.0))
    FST = 8.0
    focus(lambda f: depth(DOOR, f) * 0.7)
    # r2: the soft foreground is low now (the charred post read as a black slab at the right edge): a fallen, charred roof
    # beam and a drift of ash and burned thatch across the lower right corner, 1.3-2 m out; ash, char and debris over the plaza
    p0, fw0, rt0, up0 = CARD_CAM(HD)
    fh0 = fw0.to_2d().normalized().to_3d()
    rh0 = rt0.to_2d().normalized().to_3d()
    PG_ = KB()
    q0 = p0 + fh0 * 1.5 + rh0 * 0.75
    q0.z = 0.0
    PG_.beam(q0 + rh0 * 0.5 + Vector((0, 0, 0.12)), q0 + fh0 * 1.6 - rh0 * 0.3 + Vector((0, 0, 0.35)), 0.14, 0.12, '#1e1b19')
    PG_.ico(tuple(q0 + fh0 * 0.4), 0.9, '#5a5650', sq=(0.9, 0.6, 0.16), seed=3, jit=0.3)
    rd = random.Random(61)
    for k in range(70):                                       # burned thatch tufts in the corner drift
        c_ = q0 + fh0 * rd.uniform(-0.2, 1.4) + rh0 * rd.uniform(-0.6, 0.8)
        a = rd.uniform(0, 6.28)
        PG_.poly([c_ + Vector((0, 0, 0.12)), c_ + Vector((0.25 * math.cos(a), 0.25 * math.sin(a), 0.05)), c_ + Vector((0.22 * math.cos(a + 0.2), 0.22 * math.sin(a + 0.2), 0.16))],
                 [(0, 1, 2), (2, 1, 0)], rd.choice(('#2b2724', '#4a4440', '#3a3530')))
    for k in range(220):                                      # the plaza: ash patches, charred sticks, fallen thatch, debris
        x, y = rd.uniform(-20, 14), rd.uniform(-10, 14)
        if (Vector((x, y)) - p0.to_2d()).length < 1.2:
            continue
        kind = k % 3
        if kind == 0:
            r_ = rd.uniform(0.3, 1.1)
            PG_.poly([(x + r_ * math.cos(a) * rd.uniform(0.6, 1.2), y + r_ * math.sin(a) * rd.uniform(0.5, 1.0), 0.012) for a in [i * 0.9 for i in range(7)]],
                     [tuple(range(7))], rd.choice(('#8a857c', '#77736c', '#9a958c')))
        elif kind == 1:
            PG_.obox((x, y, 0.04), (rd.uniform(0.2, 0.7), 0.035, 0.03), (0, 0, rd.uniform(0, 180)), rd.choice(('#1e1b19', '#2b2724')))
        else:
            a = rd.uniform(0, 6.28)
            PG_.poly([(x, y, 0.02), (x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), 0.03), (x + 0.3 * math.cos(a + 0.5), y + 0.3 * math.sin(a + 0.5), 0.05)],
                     [(0, 1, 2), (2, 1, 0)], rd.choice(('#3a3530', '#5a524a', '#2b2724')))
    PG_.build('fg_debris')
    # low smoke drifting across the plaza (two dark soft sheets, slow, left to right)
    lsm = k_soft_mat('lowsmoke', '#4a4642', alpha=0.45, edge=0.9, noise=0.65)
    for k in range(3):
        ob = k_plane(f'lowsmoke{k}', 26.0, 4.5, lsm)
        b0 = Vector((-2.0 + 9 * k, -6.0 + 7 * k, 1.6 + 0.8 * k))
        ob.rotation_euler[2] = math.atan2(p0.y - b0.y, p0.x - b0.x) + math.pi / 2
        for i in range(3):
            fkeys(ob, 'location', i, [(b0 + Vector((-0.5, 0.35, 0.02)) * (f / FPS))[i] for f in range(NK)], interp='LINEAR', squeeze=False)
    # ash flecks crossing low and slow (5 drifting groups)
    am = k_emit_mat('ashfleck', '#d6d2ca', 0.6)
    ra = random.Random(250)
    for g in range(5):
        fb = KB()
        for k in range(50):
            x, y, z = ra.uniform(-14, 14), ra.uniform(-16, 16), ra.uniform(0.2, 4.0)
            s_ = ra.uniform(0.015, 0.035)
            fb.poly([(x, y, z), (x + s_, y, z + s_ * 0.3), (x + s_ * 0.3, y + s_ * 0.5, z + s_)], [(0, 1, 2), (2, 1, 0)], '#d6d2ca')
        ob = fb.build(f'ash_flecks{g}')
        ob.data.materials[0] = am
        vx, vy = -0.35 - 0.1 * g, 0.25 + 0.05 * g
        for i, v_ in enumerate((vx, vy, -0.02)):
            fkeys(ob, 'location', i, [(-8.0 if i == 0 else 0.0) + v_ * f / FPS + 0.08 * math.sin(f / FPS * 0.7 + g) for f in range(NK)], interp='LINEAR', squeeze=False)
    # the smoke veil crossing the lens over the last 10 frames (B7 opens through smoke)
    vm = k_soft_mat('veil', '#8f8b86', alpha=0.85, edge=0.75, noise=0.5)
    veil = k_plane('veil', 3.2, 2.4, vm)
    for f in range(NK):
        p, fw, rt, up = CARD_CAM(f)
        u = (L10(f) - (n - 10)) / 14.0
        q = p + fw * 0.9 + rt * (2.6 - 3.6 * u) + up * 0.1
        veil.location = q
        veil.rotation_euler = (0, 0, math.atan2(p.y - q.y, p.x - q.x) + math.pi / 2)
        veil.color = (1, 1, 1, 1.0 if u > -0.4 else 0.0)
        veil.keyframe_insert('location', frame=f)
        veil.keyframe_insert('rotation_euler', frame=f)
        veil.keyframe_insert('color', index=3, frame=f)

elif CAM10 in ('lower10', 'crackR'):
    # ================================================================ the belfry: floor opening, tackle, haulers
    HX, HY = 23.97, -8.94
    OX0, OX1, OY0, OY1 = 23.12, 24.82, -9.70, -8.18
    inop = lambda v: OX0 - 0.06 < v.x < OX1 + 0.06 and OY0 - 0.06 < v.y < OY1 + 0.06 and v.z > BF - 0.5
    remove_ob('belfry_floor')
    remove_ob('scorch_floor')
    for nm_ in ('ash0', 'ash1', 'ash2', 'char'):
        strip_verts(nm_, inop)
    FL = KB()
    rp = random.Random(4)
    for j in range(9):
        x0 = IX0 + (IX1 - IX0) * j / 9
        x1 = x0 + (IX1 - IX0) / 9
        col = rp.choice((PLANK, '#735a42', '#86694c'))
        segs = [(IY0, IY1)] if j not in (4, 5, 6) else [(IY0, OY0), (OY1, IY1)]
        for a, b in segs:
            FL.box(x0 + 0.005, a, BF - 0.08, x1 - 0.005, b, BF + 0.02, col)
        if j in (4, 5, 6):                                  # saw-pale cut ends, nail holes
            for yy, s_ in ((OY0, -1), (OY1, 1)):
                FL.box(x0 + 0.006, yy - s_ * 0.004, BF - 0.079, x1 - 0.006, yy + s_ * 0.001, BF + 0.019, '#c9a878')
                for xn in (x0 + 0.12, x1 - 0.12):
                    FL.box(xn - 0.01, yy - s_ * 0.06 - 0.01, BF + 0.02, xn + 0.01, yy - s_ * 0.06 + 0.01, BF + 0.023, '#1c1815')
    FL.box(IX0 - 0.01, IY0 - 0.01, BF + BH - 0.1, IX1 + 0.01, IY1 + 0.01, BF + BH, TIMBER)
    for j in range(6):
        y = IY0 + 0.25 + (IY1 - IY0 - 0.5) * j / 5
        FL.box(IX0, y - 0.09, BF + BH - 0.32, IX1, y + 0.09, BF + BH - 0.1, TIMBER_DK)
    FL.box(IX0, HY - 0.09, BF + BH - 0.52, IX1, HY + 0.09, BF + BH - 0.32, TIMBER_DK)       # the joist the strop is round
    FL.box(IX0 + 0.1, IY1 - 1.0, BF + 0.021, IX0 + 1.0, IY1 - 0.1, BF + 0.025, '#2a231d')
    for xj in (HX - 0.45, HX + 0.45):                       # two joists exposed below, 0.9 m apart, north-south
        FL.box(xj - 0.07, IY0, BF - 0.34, xj + 0.07, IY1, BF - 0.08, '#4f3a29')
    # the shaft below: near-black, a faint grey slit 6 m down
    for (a, b, c_, d_) in ((OX0 - 0.1, OY0 - 0.1, OX1 + 0.1, OY0 - 0.08), (OX0 - 0.1, OY1 + 0.08, OX1 + 0.1, OY1 + 0.1),
                           (OX0 - 0.1, OY0 - 0.1, OX0 - 0.08, OY1 + 0.1), (OX1 + 0.08, OY0 - 0.1, OX1 + 0.1, OY1 + 0.1)):
        FL.box(a, b, BF - 6.2, c_, d_, BF - 0.34, '#0c0a09')
    FL.box(OX0 - 0.1, OY0 - 0.1, BF - 0.088, OX1 + 0.1, OY1 + 0.1, BF - 0.0865, '#070606')    # (the tower's solid sill slab sits
    # right under the planks (BF - 0.5 .. BF - 0.09): a black, unlit cap on it reads as the shaft; r2 found the slab showing)
    # the three lifted plank lengths, stacked askew at (22.3, -10.3): the crack half's soft foreground
    for k in range(3):
        FL.obox((22.3 + 0.04 * k, -10.3 + 0.03 * k, BF + 0.045 + 0.07 * k), (0.28, 0.76, 0.035), (0, 0, 8 - 9 * k), rp.choice((PLANK, '#735a42', '#86694c')))
        FL.obox((22.3 + 0.04 * k, -10.3 + 0.03 * k - 0.76 * math.cos(math.radians(8 - 9 * k)), BF + 0.045 + 0.07 * k), (0.28, 0.006, 0.034), (0, 0, 8 - 9 * k), '#c9a878')
    _fl = FL.build('belfry_floor')
    _void = k_emit_mat('void_black', '#000000', 0.0)                # (r2: the shaft and its cap unlit black: lamps lit them grey)
    for i_, m_ in enumerate(_fl.data.materials):
        if m_ and m_.name in ('#070606', '#0c0a09'):
            _fl.data.materials[i_] = _void
    slit = kquad('shaft_slit', (HX + 0.45, HY, BF - 0.084), (0, 1, 0), (1, 0, 0), 1.1, 0.035, k_emit_mat('slit', '#5c5f64', 0.35))
    # charred beam ends, fallen thatch char, droppings on the sills (the empty set has ash and corners already)
    CT = KB()
    rc_ = random.Random(12)
    for k in range(40):
        x, y = rc_.uniform(IX0 + 0.2, IX1 - 0.2), rc_.uniform(IY0 + 0.2, IY1 - 0.2)
        if OX0 - 0.2 < x < OX1 + 0.2 and OY0 - 0.2 < y < OY1 + 0.2:
            continue
        CT.obox((x, y, BF + 0.025), (rc_.uniform(0.05, 0.2), 0.012, 0.005), (0, 0, rc_.uniform(0, 180)), rc_.choice(('#2b2724', '#3a332b', '#1c1a18')))
    for side, (o, u, n_) in walls.items():
        o, u, n_ = Vector(o), Vector(u), Vector(n_)
        for k in range(10):
            p = o + u * (au0 + rc_.uniform(0.1, AW - 0.1)) + n_ * rc_.uniform(0.1, WT - 0.1) + Vector((0, 0, ASILL + 0.012))
            CT.ico(tuple(p), 0.012, '#e8e6de', sq=(1.2, 1.0, 0.4), seed=k)
    CT.build('belfry_char')
    # the strop round the joist, the wooden double block (sheave axis at BF + 2.6 over H)
    BZ = BF + (float(os.environ.get('CRACK_BZ', '1.95')) if CAM10 == 'crackR' else 2.6)   # (crack: the falls' screen angles match crackL's 38 / 27)
    BK = KB()
    AXD = Vector((math.cos(math.radians(40.5 + 90)), math.sin(math.radians(40.5 + 90)), 0))     # the sheave axis: across the view
    for s_ in (-1, 0, 1):
        c_ = Vector((HX, HY, BZ)) + AXD * 0.065 * s_
        BK.obox(tuple(c_ + Vector((0, 0, 0.02))), (0.018, 0.13, 0.14), (0, 0, 40.5 + 90 + 90), '#5a4430')
    for s_ in (-1, 1):
        c_ = Vector((HX, HY, BZ)) + AXD * 0.032 * s_
        BK.cyl(c_ - AXD * 0.012, c_ + AXD * 0.012, 0.075, 0.075, '#6a5038', n=10)
    BK.cyl(Vector((HX, HY, BZ)) - AXD * 0.1, Vector((HX, HY, BZ)) + AXD * 0.1, 0.014, 0.014, '#2e2a26', n=6)
    BK.torus((HX, HY, BZ + 0.2), 0.05, 0.012, '#2e2a26', n=10, m=4, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
    BK.build('tackle_block')
    for s_ in (-1, 1):
        k_rope(f'strop{s_}', (lambda f, s_=s_: [Vector((HX + 0.04 * s_, HY, BZ + 0.22)), Vector((HX + 0.08 * s_, HY + 0.02 * s_, BF + BH - 0.55)),
                                                 Vector((HX + 0.1 * s_, HY - 0.1, BF + BH - 0.42))]), 0.018, '#a88d62', 1)
    # b1895 still hanging in the east arch, dulled with soot
    if 'S' in BELLS:
        bm_ = BELLS['S'].get('mat')
        if bm_ and bm_.use_nodes:
            for nd in bm_.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    sk = nd.inputs['Base Color']
                    if sk.links:
                        mx = bm_.node_tree.nodes.new('ShaderNodeMixRGB')
                        mx.blend_type = 'MULTIPLY'
                        mx.inputs['Fac'].default_value = 1.0
                        mx.inputs['Color2'].default_value = (0.42, 0.4, 0.39, 1)
                        bm_.node_tree.links.new(sk.links[0].from_socket, mx.inputs['Color1'])
                        bm_.node_tree.links.new(mx.outputs[0], sk)
                    nd.inputs['Roughness'].default_value = 0.8
    # the lowered bell: b1889 on the tackle
    LB = BL['build_bell']('b1889', (HX, HY, BF + 1.5), name='lowered')
    LTOP = LB['top']
    R_B = 0.71 / 2
    # ---- the camera and the descent
    PITCH = math.radians(-12.0)
    CZ = BF + float(os.environ.get('CRACK_CZ', '1.15' if CAM10 == 'crackR' else '1.55'))   # (r2: crack lens lowered so the
    # opening's near edge rides at ~35 % and the lip sinks below the floor on the third pay, as crackL; the haulers sit higher)
    PHI = math.radians(43.8)                                # the approach (camera -> H)

    def T_of(f):
        return f / FPS - 1.0

    if CAM10 == 'crackR':
        def descent(T):
            P = [(0.0, 1.1, 0.00, 0.24), (1.5, 2.6, 0.25, 0.50), (3.0, 4.1, 0.51, 0.76), (4.5, 5.7, 0.77, 1.00)]
            if T <= 0:
                return 0.03 * T
            for t0, t1, p0, p1 in P:
                if T < t0:
                    return p0 - 0.01 * (t0 - T) / 0.4
                if T <= t1:
                    s = (T - t0) / (t1 - t0)
                    return p0 + (p1 - p0) * s * s * (3 - 2 * s)
            return 1.00 + 0.13 * min(1.0, (T - 5.7) / 2.0) ** 0.8
        PAYS = [(0.0, 1.1), (1.5, 2.6), (3.0, 4.1), (4.5, 5.7)]
        CHECKS = [b for a, b in PAYS]

        def swing12(T):
            kick = sum(math.exp(-(T - tc) / 1.4) for tc in CHECKS if T > tc)
            a = (0.72 + 0.3 * kick) * math.sin(2 * math.pi * T / 2.7)
            b = (0.3 + 0.12 * kick) * math.sin(2 * math.pi * T / 2.7 + 1.4)
            tw = 2.5 * (1 - math.cos(2 * math.pi * (T + 1.0) / 12.0))
            return a, b, tw

        def lean12(T, mx):
            if T <= 0:
                return 0.0
            for t0, t1 in PAYS:
                if t0 <= T <= t1:
                    return mx * k_smooth((T - t0) / (t1 - t0))
            last = max((b for a, b in PAYS if b < T), default=None)
            if last is None:
                return 0.0
            d = T - last
            if d < 3 / FPS:
                return mx + (-0.5 - mx) * d / (3 / FPS)
            return -0.5 * math.exp(-(d - 3 / FPS) / 0.3)

        AXIS_PX = 1056 - 634                                 # the mirror of crackL's 634

        def cam_at(f, dh, dl):
            Hp = Vector((HX, HY, 0))
            base = Hp - Vector((math.cos(PHI), math.sin(PHI), 0)) * dh
            base.z = CZ
            yaw = PHI - dl
            fwd = Vector((math.cos(yaw) * math.cos(PITCH), math.sin(yaw) * math.cos(PITCH), math.sin(PITCH)))
            dsub = dh + 0.5
            return base + fwd * (0.02 * dsub * f / (NK - 1)), fwd
        # solve the camera so that at T = 0 the lip is 317 px wide and the axis at x 422 (iterate)
        dh, dl = 4.1, math.radians(3.3)
        f0 = 24
        for it in range(30):
            p_, fw_ = cam_at(f0, dh, dl)
            CAMK.clear()
            for f in range(NK):
                p, fw = cam_at(f, dh, dl)
                CAMK.append((p, p + fw * 5.0, 35.0))

            def lip_z(f, target):
                lo, hi = BF - 2.0, BF + 3.0
                for _ in range(50):
                    m = (lo + hi) / 2
                    if proj((HX, HY, m), f)[1] > target:
                        hi = m
                    else:
                        lo = m
                return (lo + hi) / 2
            z0 = lip_z(f0, 0.55)
            p, fw, rt, up = CARD_CAM(f0)
            xl, xr = proj(Vector((HX, HY, z0)) - rt * R_B, f0)[0], proj(Vector((HX, HY, z0)) + rt * R_B, f0)[0]
            wpx = (xr - xl) * 1056
            ax = proj((HX, HY, z0), f0)[0] * 1056
            dh *= wpx / 317.0
            dl += math.atan((ax - AXIS_PX) / (35.0 / 20.25 * 1080)) * 0.9
        print('CH10 crackR camera solve: dh', round(dh, 3), 'yaw off', round(math.degrees(dl), 2), 'cam', tuple(round(v, 3) for v in CAMK[0][0]), 'lip w', round(wpx, 1), 'axis', round(ax, 1), flush=True)
        LIPZ, SWG = [], []
        for f in range(NK):
            T = T_of(f)
            LIPZ.append(lip_z(f, (55.0 - 17.0 * descent(T)) / 100.0))
            SWG.append(swing12(T))
        SHOTS[CAMN] = [(f / FPS, tuple(CAMK[f][0]), tuple(CAMK[f][1]), CAMK[f][2]) for f in range(NK)]
        cam.data.sensor_fit = 'VERTICAL'
        cam.data.sensor_height = 20.25
        FST = 4.0
        LEAN = {'A': lambda f: -lean12(T_of(f - f % 2), 2.5), 'B': lambda f: -lean12(T_of(f - f % 2 - 3), 2.0)}
    else:
        n = 150
        # the same position and heading (solved for the crack: the default solution), 16:9 35 mm, a 0.3 m push toward H
        dh, dl = float(os.environ.get('B7_DH', '4.06')), math.radians(float(os.environ.get('B7_DL', '3.3')))
        Hp = Vector((HX, HY, 0))
        base = Hp - Vector((math.cos(PHI), math.sin(PHI), 0)) * dh
        base.z = CZ
        tow = (Hp - base).to_2d().normalized().to_3d()

        def lip_b7(f):
            u = L10(f) / 132.0
            a1 = 0.02 * 132 / FPS / 1.30
            e = 0.6 * u if u < 0 else (k_ease(u, 0.6, a1) if u <= 1 else 1.0 + a1 * (u - 1))
            return BF + 1.55 - 1.30 * e
        LIPZ = [lip_b7(f) for f in range(NK)]
        SWG = [(0.4 * math.sin(2 * math.pi * f / FPS / 2.7), 0.2 * math.sin(2 * math.pi * f / FPS / 2.7 + 1.4), 8.0 * k_smooth(L10(f) / n)) for f in range(NK)]
        setcam(lambda f: (ease_path(base, base + tow * 0.3, f, n, a0=0.5, a1=0.3), Vector((HX, HY, LIPZ[f] + 0.45)), 35.0))
        FST = 2.8
        LEAN = {'A': lambda f: -1.5 * math.sin(2 * math.pi * (f - f % 2) / FPS / 1.6), 'B': lambda f: -1.5 * math.sin(2 * math.pi * (f - f % 2) / FPS / 1.6 + math.pi)}
    # the bell on the falls: the lip on LIPZ, a pendulum swing in the rope plane (mirrored), the twist about its axis
    p_m, fw_m, rt_m, up_m = CARD_CAM(NK // 2)
    RPL = rt_m.to_2d().normalized().to_3d()                  # the rope plane's horizontal direction (across the view)
    pv = LB['pivot']
    BELLM = []
    for f in range(NK):
        a, b, tw = SWG[f]
        Lp = BZ - LIPZ[f]
        off = RPL * (Lp * math.sin(math.radians(a))) + fw_m.to_2d().normalized().to_3d() * (Lp * math.sin(math.radians(b)) * 0.5)
        top = Vector((HX, HY, LIPZ[f] + LTOP)) + off * (LTOP / max(0.3, Lp)) * 0.0 + off
        Rm = Matrix.Rotation(math.radians(a), 4, fw_m.to_2d().normalized().to_3d()) @ Matrix.Rotation(math.radians(tw), 4, 'Z')
        BELLM.append(Matrix.Translation(top) @ Rm)
    k_bake_obj(pv, [tuple(M.to_translation()) for M in BELLM], 'location')
    k_bake_obj(pv, [tuple(M.to_euler()) for M in BELLM], 'rotation_euler')
    # the haulers: locked cards on the rope-erased cells (pf3n / pf1n mirrored), leaning about their feet on twos
    if CAM10 == 'crackR':
        pc_, fc_, rc_, uc_ = CARD_CAM(NK // 2)
        fh_ = fc_.to_2d().normalized()

        def _onray(deg, dist):
            a_ = math.radians(deg)
            d_ = Vector((fh_.x * math.cos(a_) - fh_.y * math.sin(a_), fh_.x * math.sin(a_) + fh_.y * math.cos(a_)))
            dist = min(dist, (IX1 - 0.45 - pc_.x) / d_.x if d_.x > 0 else dist, (IY1 - 0.45 - pc_.y) / d_.y if d_.y > 0 else dist)
            return Vector((pc_.x + d_.x * dist, pc_.y + d_.y * dist, BF))
        A_FOOT = _onray(-float(os.environ.get('A_DEG', '10.5')), float(os.environ.get('A_DIST', '5.6')))
        B_FOOT = _onray(-float(os.environ.get('B_DEG', '17.5')), float(os.environ.get('B_DIST', '4.0')))
    else:
        A_FOOT = Vector((25.42, -9.25, BF))
        B_FOOT = Vector((23.95, -10.62, BF))
    p0 = CARD_CAM(NK // 2)[0]
    yawA = math.atan2(p0.y - A_FOOT.y, p0.x - A_FOOT.x) + math.pi / 2
    yawB = math.atan2(p0.y - B_FOOT.y, p0.x - B_FOOT.x) + math.pi / 2
    sp = kset(US)[0]
    # r2: hand over hand: each hauler alternates his rope cell with the second-phase pay-out cell (pj, round 5; rope
    # erased, fists in set.json) through the pays, on twos with the 3-frame cross-fade; the fall ends in the fist shown
    def alt_beats(c0, c1, lag, period):
        bts = [(-999, c0, True)]
        cur = 0
        for f in range(0, NK, 2):
            if CAM10 == 'crackR':
                T = T_of(f - lag)
                on = any(t0 <= T <= t1 for t0, t1 in PAYS)
            else:
                on = True
            if on and (f - lag) % period == 0 and f - lag > 0:
                cur = 1 - cur
                bts.append((f, (c0, c1)[cur], True))
        return bts
    HA = Fig('haulerA', US, k_steps(alt_beats('pf3n', 'pj1n', 0, 14 if CAM10 == 'crackR' else 20), xf=0), lambda f: A_FOOT, yaw=yawA, lean=LEAN['A'],
             tint=(0.95, 0.95, 0.97), bob=lambda f: -0.01 * max(0.0, -LEAN['A'](f)) / 2.5)
    HB = Fig('haulerB', US, k_steps(alt_beats('pf1n', 'pj2n', 4, 14 if CAM10 == 'crackR' else 20), xf=0), lambda f: B_FOOT, yaw=yawB, lean=LEAN['B'],
             tint=(0.95, 0.95, 0.97), bob=lambda f: -0.01 * max(0.0, -LEAN['B'](f)) / 2.5)
    FIST = {'pf3n': (205, 66), 'pf1n': (213, 74), 'pj1n': (147, 48), 'pj2n': (177, 53)}
    for ob_ in list(HA.obs.values()) + list(HB.obs.values()):   # (r2: the cross-fades dithered with hashed alpha)
        ob_.data.materials[0].blend_method = 'BLEND'
        ob_.data.materials[0].show_transparent_back = False

    def fist_end(fig, cell, f):
        cell = max(fig.show[f], key=lambda e: e[2])[0]
        w = fig.world(f, cell, *FIST[cell])
        c_ = CARD_CAM(f)[0]
        return c_ + (w - c_) * (1.0 + 0.07 / max(0.1, (w - c_).length))
    # the falls: crown loop -> up to its sheave -> over -> down to the fist; the lay scrolls toward the block at the bell's speed
    SHR = 0.075
    PAID = [LIPZ[0] - z for z in LIPZ]

    def fall_pts(i, f):
        fig, cell = (HA, 'pf3n') if i == 0 else (HB, 'pf1n')
        end = fist_end(fig, cell, f)
        C = Vector((HX, HY, BZ)) + AXD * (0.032 * (1 if i == 0 else -1))
        crown = BELLM[f] @ Vector((0.0, 0.0, 0.0)) + AXD * (0.03 * (1 if i == 0 else -1)) + Vector((0, 0, -0.015))
        uh = (end - C).to_2d()
        uh = uh.normalized().to_3d() if uh.length > 1e-4 else Vector((1, 0, 0))
        du, dz = (end - C).dot(uh), (end - C).z
        D = math.hypot(du, dz)
        phi = math.atan2(dz, du)
        th = phi + math.acos(min(1.0, SHR / D))
        arc = []
        for k in range(6):
            a = math.pi + (th - math.pi) * k / 5 if th < math.pi else math.pi
            arc.append(C + uh * (SHR * math.cos(a)) + Vector((0, 0, SHR * math.sin(a))))
        a_in = arc[0].copy()
        bottom = Vector((a_in.x, a_in.y, crown.z))
        bottom = crown.lerp(bottom, 0.0)
        return [crown, crown.lerp(a_in, 0.5), a_in] + arc[1:] + [arc[-1].lerp(end, 0.5), end]

    def rope_scroll(name, i, radius=0.022, lay=0.21):
        P0 = fall_pts(i, 0)
        n_ = len(P0)
        cu = bpy.data.curves.new(name, 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_mode = 'OBJECT'
        cu.bevel_object = AK['rope_profile'](round(radius, 4))
        cu.use_fill_caps = True
        cu.twist_mode = 'MINIMUM'
        spl = cu.splines.new('POLY')
        spl.points.add(n_ - 1)
        ob = bpy.data.objects.new(name, cu)
        sc.collection.objects.link(ob)
        cu.materials.append(mat('#a88d62'))
        recs = [fall_pts(i, f) for f in range(NK)]
        tilts = []
        for f in range(NK):
            L_, tl = 0.0, []
            for k in range(n_):
                if k:
                    L_ += (recs[f][k] - recs[f][k - 1]).length
                tl.append(2 * math.pi * (L_ + PAID[f]) / lay)
            tilts.append(tl)
        for k in range(n_):
            spl.points[k].co = (*recs[0][k], 1.0)
            for c in range(3):
                k_bake(cu, f'splines[0].points[{k}].co', c, [recs[f][k][c] for f in range(NK)])
            k_bake(cu, f'splines[0].points[{k}].tilt', 0, [tilts[f][k] for f in range(NK)])
        return ob, recs
    FALLS = [rope_scroll(f'fall{i}', i) for i in range(2)]
    # the slack coiled on the floor behind each hauler
    for nm_, ft in (('A', A_FOOT), ('B', B_FOOT)):
        bk = (ft - Vector((HX, HY, BF))).to_2d().normalized().to_3d()
        cc = ft + bk * 0.45
        cc.x = min(IX1 - 0.3, max(IX0 + 0.3, cc.x))
        cc.y = min(IY1 - 0.3, max(IY0 + 0.3, cc.y))
        k_coil(f'coil{nm_}', (cc.x, cc.y, BF), '#a88d62', radius=0.02, R=0.25, turns=5, seed=3 if nm_ == 'A' else 7)
    remove_ob('shaft_grey')                                 # (r2: its volume filled the opening with a pale glow)
    so_ = bpy.data.objects.get('grey_shaft')                # (the empty set's grey spot lit the opening's black cap: re-aimed at the
    if so_:                                                 #  floor by the plank stack, out of the bell's way)
        so_.data.energy = 900.0
        so_.rotation_euler = (Vector((21.7, -10.9, BF)) - so_.location).to_track_quat('-Z', 'Y').to_euler()
    # cold light from outside the east arch; a weak warm-grey floor bounce
    la = bpy.data.lights.new('east_cold', 'AREA')
    la.shape, la.size, la.size_y = 'RECTANGLE', AW, ASPR + AW / 2 - ASILL
    la.color, la.energy = (0.80, 0.88, 1.0), float(os.environ.get('EASTE', '900'))
    lo = bpy.data.objects.new('east_cold', la)
    sc.collection.objects.link(lo)
    lo.location = (TX1 + 0.5, TCY, BF + (ASILL + ASPR + AW / 2) / 2)
    lo.rotation_euler = Vector((-1.0, 0.15, -0.15)).to_track_quat('-Z', 'Y').to_euler()
    lb_ = bpy.data.lights.new('floor_warm', 'AREA')
    lb_.size, lb_.color, lb_.energy = 3.0, (0.9, 0.86, 0.8), 25.0
    lbo = bpy.data.objects.new('floor_warm', lb_)
    sc.collection.objects.link(lbo)
    lbo.location = (HX - 0.6, HY - 0.8, BF + 0.1)
    lbo.rotation_euler = (math.pi, 0, 0)
    # smoke from the town drifting past the arches, slow
    for k, (x, y) in enumerate(((34.0, -14.0), (31.0, 2.0), (12.0, -24.0), (40.0, -4.0))):
        k_smoke_thread(f'town_smoke{k}', (x, y, 2.0), 18.0, lean=(-0.3, 0.35), w0=0.5, w1=3.0, col='#7a7672', alpha=0.4, n=7, seed=60 + k, rise=0.8)
    # focus on the bell
    focus(lambda f: depth((HX, HY, LIPZ[f] + 0.35), f))
    # the contract report (crack) / the composition (B7)
    if CAM10 == 'crackR':
        for T in (0.0, 2.84, 5.7, 7.7):
            f = int(round((T + 1.0) * FPS))
            p, fw, rt, up = CARD_CAM(f)
            lc = BELLM[f] @ Vector((0, 0, -LTOP))
            xl, xr = proj(lc - rt * R_B, f)[0] * 1056, proj(lc + rt * R_B, f)[0] * 1056
            cx, cy = proj(lc, f)
            fa = [proj(fist_end(HA, 'pf3n', f), f), proj(fist_end(HB, 'pf1n', f), f)]
            ang = []
            for i in range(2):
                rec = FALLS[i][1][f]
                a_, b_ = proj(rec[-3], f), proj(rec[-1], f)
                ang.append(round(math.degrees(math.atan2((a_[1] - b_[1]) * 1080, (b_[0] - a_[0]) * 1056)), 1))
            ne = proj((HX, OY0, BF), f)[1]
            body = proj(A_FOOT + Vector((0, 0, 0.75)), f)
            hat = proj(HA.top(f), f)
            print(f'CH10 CRACK T={T}: lip width {round(xr - xl)} px (317), axis x {round(cx * 1056)} (422), lip y {round(cy * 100, 1)} % '
                  f'({round(55 - 17 * descent(T), 1)}), near edge y {round(ne * 100, 1)} %, falls (deg on screen, from the fist up toward the block) {ang}, '
                  f'A body x {round((1056 - body[0] * 1056) / 960 * 100, 1)} % of 960 from the outer edge (17), A fist y {round(fa[0][1] * 100, 1)} % (80), '
                  f'A hat y {round(hat[1] * 100, 1)} % (89), B fist x {round(fa[1][0] * 1056)}', flush=True)
    else:
        for f in (HD, HD + 132, NK - 1):
            print('CH10 B7 f', L10(f), 'lip z', round(LIPZ[f] - BF, 3), 'bell x,y', tuple(round(v, 3) for v in proj((HX, HY, LIPZ[f]), f)),
                  'north headstock x', round(proj((TCX, TY1 - WT / 2, BEAM_Z), f)[0], 3), 'b1895 x', round(proj((TX1 - WT / 2, TCY, BEAM_Z - 0.4), f)[0], 3),
                  'A x', round(proj(A_FOOT + Vector((0, 0, 0.8)), f)[0], 3), 'B fist', tuple(round(v, 3) for v in proj(fist_end(HB, 'pf1n', f), f)), flush=True)

for a_, kw_ in DEFER:
    k_smoke_thread(*a_, **kw_)
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FST))
print('CH10 built', CAM10, 'frames', NK, 'cards', len(KFIGS), flush=True)
