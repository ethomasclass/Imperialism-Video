# SET 6 r2: the seven shots, staged again (exec'd by set06_r2.py). What each one's motion is:
#   01 the Ancon comes down the chamber at the lens; 02 the mule tows across the frame; 04 the water falls 5.8 m and she goes
#   down with it; 03 the gates swing; 05 she rises; 06 the container ship runs past; 07 Panama's flag goes up.
def water_level_r2():
    a, b = {'s06_01': (-3.0, -3.0), 's06_02': (-3.0, -3.0), 's06_04': (-3.2, -9.0), 's06_05': (-10.8, -7.4),
            's06_06': (-2.6, -2.6)}.get(CAMN, (-11.0, -11.0))
    if CAMN == 's06_04' and DIRN == 'up':
        a, b = b, a
    return lambda f: a + (b - a) * f / (N - 1)                       # already under way at the cut, still running at the end


def smoke(name, at_fn, wind=None, dens=0.5, size=3.2, col=None):
    """drawn soft puffs off the funnel (the r1 volume blobs read as a smudge); built in clouds(), after the camera"""
    LATER.append(lambda: smoke_now(name, at_fn))


def smoke_now(name, at_fn0):
    at_fn = lambda f: at_fn0(min(N - 1, max(0, int(round(f)))))
    if T99:
        puffs(name, at_fn, n=9, period=150, rise=10.0, wind=(4.0, 7.0), r0=1.0, r1=4.2, cols=('#6d6c69', '#8d8b84', '#aba79c'), alpha=0.22, seed=4)
    else:
        puffs(name, at_fn, n=15, period=150, rise=15.0, wind=(7.0, 12.0), r0=1.0, r1=6.0, cols=('#3b3a39', '#5c5853', '#857e74'), alpha=0.5, seed=4)


def walker(nm, name, x, y0, v, frames, flip, seed=1, h=1.72):
    c = Card(nm, h, seed=seed, breath=(0.0, 3.0))
    walk_states(c, name, ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6'], (x, y0, ZTOP + 0.12), (x, y0 + v * (N - 1) / FPS, ZTOP + 0.12), 0, N - 1, 0.27, frames,
                flip=flip, phase=seed)
    return c


def driver(nm, xs, ys, name='ep4_canal_worker_v1', face=180, end=1):
    """the operator stands in the cab well: the sill hides his legs"""
    c = Card(nm, 1.66, seed=31, breath=(0.004, 3.3))
    for f in range(N):
        ft = mule_world(xs, ys(f), Vector((end * 4.15, 0.1, 1.15)))
        cl, fl, _ = pick(name, face, ft, cam_at(twos(f)))
        c.set(f, name, cl, fl, ft)
    return c


ZC = ZTOP + 0.12


def shot2_s06_01():
    """the wide, from the walkway of the closed lower gates: the Ancon comes down the chamber at the lens between the two
    walls, a mule ahead on each wall, the two lines in a V to her bow"""
    yc = lambda f: -17.0 - 1.55 * f / FPS
    root, ch, mules = setup_1914(yc, lambda f: 0.0, mule_lead=11.0)

    def camf(f):
        u = f / (N - 1)
        return Vector((-34.5 + 0.8 * u, -147.2, 3.0 + 0.5 * u)) + drift(f, 0.01), Vector((-25.2, -100.0, 5.6)), 25, 48.0, 8.0
    bake_camera(camf)
    AIM[:] = [(-25.2, -100, 0), 2.0, (('cum2', -21, 6, 25, False), ('cum0', 24, 8, 21, True))]
    fr = list(range(N))
    driver('drvW', mules[0][1], mules[0][2])
    driver('drvC', mules[1][1], mules[1][2], name='ep4_canal_worker_v4')
    crowd_line('cw', (-3.4, -122.0, ZC), (-2.4, -60.0, ZC), 11, 250, fr, WORKERS + GOLD, 21)
    crowd_line('ww', (-49.5, -124.0, ZC), (-50.5, -70.0, ZC), 7, 100, fr, WORKERS + GOLD, 23)
    stander('eng', 'ep4_goldroll_f', (-44.0, -127.0, ZC), 60, fr, seed=13, h=1.76)
    stander('hand', 'ep4_canal_worker_v3', (-43.6, -129.0, ZC), 40, fr, seed=14)
    gulls((-25.0, -70.0, 0), n=4, rad=30, z=28, seed=5)
    haze_box('hz01', (-44, -150, -11), (-8, 40, 30), 0.0018)


def shot2_s06_02():
    """the tow: side on from the centre wall, the mule rolls south across the frame, the line taut back to the bow that
    follows it in; a man walks with it"""
    v = 1.55
    yc = lambda f: 0.0 - v * (f - N / 2) / FPS
    root, ch, mules = setup_1914(yc, lambda f: 0.0, mule_lead=12.5)
    ym = mules[1][2](N / 2)

    def camf(f):
        u = f / (N - 1)
        return Vector((8.2, ym - 2.4 - 1.0 * u, 2.0)) + drift(f, 0.01), Vector((-6.5, ym + 3.6 - 1.0 * u, 2.9)), 27, 14.0, 7.0
    bake_camera(camf)
    AIM[:] = [(-6.5, ym + 3.6, 0), 4.0, (('cum0', -17, 8, 24, False), ('cum2', 20, 9, 26, True))]
    fr = list(range(N))
    driver('drvC', mules[1][1], mules[1][2])
    driver('drvW', mules[0][1], mules[0][2], name='ep4_canal_worker_v4')
    walker('wk1', 'ep4_canal_worker', -2.6, ym - 4.9 + v * N / FPS / 2, -v, fr, True, 2)
    stander('eng', 'ep4_goldroll_f', (-2.2, ym + 8.4, ZC), 235, fr, seed=13, h=1.76)
    stander('kp', 'ep4_goldroll_k', (-2.9, ym + 10.0, ZC), 255, fr, seed=15, h=1.74)
    crowd_line('ww', (-49.5, ym - 14, ZC), (-49.5, ym + 12, ZC), 5, 90, fr, WORKERS, 23)
    haze_box('hz02', (-44, -160, -11), (0, 60, 25), 0.0015)


def shot2_s06_03():
    """the gates swing back into the walls and open the way to the sea; the Ancon waits, low now, at the right"""
    yc = lambda f: -38.0
    root, ch, mules = setup_1914(yc, gate_open_fn(14, N - 14), mule_lead=-7.0)

    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((7.4, -126.5, 5.4)) + Vector((-0.5 * u, -0.6 * u, -0.2 * u)) + drift(f, 0.01)
        return p, Vector((-17.5 - 2.5 * u, -140.0 - 1.5 * u, -2.8 + 0.4 * u)), 21, 14.0, 8.0
    bake_camera(camf)
    AIM[:] = [(-17.5, -140, 0), 5.0, (('cum2', -20, 8, 26, False), ('cum0', 19, 9, 22, True))]
    fr = list(range(N))
    for i, (key, dist) in enumerate((('ww', 6.0), ('we', 5.0), ('we', 12.0))):     # gate men ride the leaves
        leaf, yaws = GATES[key]
        hin = Vector(leaf.location)
        side = 1 if key == 'ww' else -1
        nm_ = ['ep4_canal_worker_v2', 'ep4_canal_worker', 'ep4_canal_worker_v5'][i]
        card = Card(f'tender{i}', 1.72, seed=40 + i, breath=(0.004, 3.0 + i * 0.4))
        for f in fr:
            y = yaws[f]
            foot = hin + Vector((dist * math.cos(y) - side * 1.05 * math.sin(y), dist * math.sin(y) + side * 1.05 * math.cos(y), ZTOP + 0.74))
            c, fl, _ = pick(nm_, math.degrees(math.pi / 2 - y) + 180, foot, cam_at(twos(f)))
            card.set(f, nm_, c, fl, foot)
    stander('gt_c', 'ep4_goldroll_f', (-3.4, -147.0, ZC), 300, fr, seed=45, h=1.76)
    stander('gt_d', 'ep4_canal_worker_v4', (3.4, -135.4, ZC), 230, fr, seed=46)
    stander('gt_e', 'ep4_canal_worker_v6', (-3.6, -131.4, ZC), 215, fr, seed=47)
    stander('gt_f', 'ep4_goldroll_k', (-2.9, -129.8, ZC), 235, fr, seed=48, h=1.75)
    crowd_line('ww', (-49.0, -166.0, ZC), (-49.5, -128.0, ZC), 6, 90, fr, WORKERS, 24)
    gulls((-24.0, -190.0, 0), n=4, rad=25, z=18, seed=8)
    haze_box('hz03', (-44, -170, -11), (0, -40, 30), 0.0018)


def shot2_s06_04():
    """the hold (no music): from the coping by the closed gates. The water runs out of the chamber: the wet wall comes up
    out of it course by course, and the Ancon goes down with it until her bow rail is level with the men on the wall"""
    yc = lambda f: -17.5
    root, ch, mules = setup_1914(yc, lambda f: 0.0, mule_lead=-4.0)

    def camf(f):
        u = f / (N - 1)
        return Vector((-8.4, -140.0 + 1.2 * u, 2.3)) + drift(f, 0.012), Vector((-29.0, -106.0, -0.3)), 25, 45.0, 8.0
    bake_camera(camf)
    AIM[:] = [(-29, -106, 0), 4.0, (('cum0', -19, 9, 24, False), ('cum2', 21, 9, 25, True))]
    fr = list(range(N))
    driver('drvC', mules[1][1], mules[1][2])
    # the gauge board: black and white half-metres down the west wall
    for k in range(24):
        box(f'tb{k}', (-42.42, -112.0, -0.6 - 0.5 * k), (0.1, 0.75, 0.5), M['black'] if k % 2 else S('mu2_fr', '#cfc8b3'))
    stander('near', 'ep4_canal_worker_v3', (-7.3, -133.6, ZC), 330, fr, seed=61)
    stander('eng', 'ep4_goldroll_f', (-6.3, -131.8, ZC), 300, fr, seed=62, h=1.77)
    crowd_line('ww', (-44.0, -126.0, ZC), (-44.0, -88.0, ZC), 9, 100, fr, WORKERS + GOLD, 32)
    crowd_line('cC', (-8.0, -118.0, ZC), (-8.0, -100.0, ZC), 4, 275, fr, WORKERS + GOLD, 33)
    _, locs = SHIP
    for i in range(6):                                             # passengers at the forecastle and boat-deck rails
        lx, ly, lz = ((62, 3.4, 7.7), (59, 4.4, 7.5), (56.5, -4.0, 7.4), (20, 5.6, 11.25), (16, 5.9, 11.25), (12, 5.6, 11.25))[i]
        nm_ = GOLD[i % 2]
        card = Card(f'guest{i}', 1.72, seed=60 + i, breath=(0.004, 3.0 + i * 0.3))
        for f in fr:
            foot = ship_world(locs[f], Vector((lx, ly, lz)))
            c, fl, _ = pick(nm_, 130 + (i % 3) * 25, foot, cam_at(twos(f)))
            card.set(f, nm_, c, fl, foot)
    gulls((-30.0, -90.0, 0), n=5, rad=40, z=22, seed=11)
    haze_box('hz04', (-60, -300, -11), (60, -20, 40), 0.0014)


def shot2_s06_05():
    """ch 12: late afternoon from over the west wall, the steamer rising in the chamber"""
    yc = lambda f: -32.0
    setup_1914(yc, lambda f: 0.0, mule_lead=10.0)

    def camf(f):
        u = ease_io(f / (N - 1))
        return Vector((-57.0 + 5.0 * u, -196.0 + 2.0 * u, 13.0 - 0.6 * u)), Vector((-25.0, -80.0, 0.5)), 34, 110.0, 9.0
    bake_camera(camf)
    AIM[:] = [(-25, -80, 0), 2.0, (('cum2', -17, 6, 24, False), ('cum0', 18, 7, 20, True))]
    fr = list(range(N))
    crowd_line('cw', (-3.0, -140.0, ZC), (-3.0, -50.0, ZC), 10, 270, fr, WORKERS + GOLD, 51)
    crowd_line('ww', (-49.3, -172.0, ZC), (-49.6, -110.0, ZC), 7, 60, fr, WORKERS + GOLD, 52)
    gulls((-40.0, -100.0, 0), n=4, rad=60, z=40, seed=13)
    haze_box('hz05', (-90, -260, -11), (60, 160, 60), 0.0016, col=(1.0, 0.86, 0.68))


def staffs2():
    """the two staffs on the centre wall below the control house: the U.S. one bare, Panama's"""
    out = {}
    stm = surf('staffm2', '#cfc9ba', rough=0.4, spec=0.4)
    for key, x, y in (('us', -5.2, 62.2), ('pa', -1.0, 66.0)):
        cyl(f'staff_{key}_base', (x, y, ZTOP), 0.45, 0.5, M['conc_dry'], n=12)
        cyl(f'staff_{key}', (x, y, ZTOP + 0.5), 0.085, 11.5, stm, n=10, r2=0.05)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x, y, ZTOP + 12.15), segments=12, ring_count=6)
        bpy.context.active_object.data.materials.append(M['brass'])
        out[key] = Vector((x, y, ZTOP))
    return out


def open_middle():
    """level water on both sides: the middle west gates stand folded in the walls, the ship runs through them"""
    for k in ('mg_ww', 'mg_we'):
        bpy.data.objects[k].rotation_euler.z = math.pi / 2
    bpy.data.objects['waterUp'].location.x += 33.6                   # (off the west chamber)
    water_plane('waterUpW', -42.5, -9.0, YM - 1.0, Y1, -2.62)


def shot2_s06_06():
    """noon: the container ship runs past the lens down the west chamber, her hull standing seven metres over the wall, the
    mules rolling with her"""
    yc = lambda f: 68.0 - 2.5 * f / FPS
    setup_1999(yc)
    for k in ('gate_ww', 'gate_we'):                               # the lower gates hold the water: shut
        ob = bpy.data.objects[k]
        ob.animation_data_clear()
        a = math.radians(18.43)
        ob.rotation_euler.z = a if k == 'gate_ww' else math.pi - a
    open_middle()
    staffs2()

    def camf(f):
        u = f / (N - 1)
        return Vector((5.6 - 0.8 * u, -117.5, 3.0)) + drift(f, 0.01), Vector((-17.5, -72.0, 6.6)), 26, 32.0, 8.0
    bake_camera(camf)
    AIM[:] = [(-17.5, -72, 0), 3.0, (('cum0', -22, 8, 24, False), ('cum2', 17, 7, 26, True))]
    fr = list(range(N))
    for i, (x, y, a) in enumerate(((1.0, -106.5, 290), (2.3, -105.6, 280), (-1.2, -80.0, 270), (-1.8, -62.0, 250))):
        stander(f'p99_{i}', OFF99, (x, y, ZC), a, fr, seed=70 + i, tint=(1.0, 1.0, 1.0) if i % 2 else (1.12, 1.08, 1.0))
    gulls((-10.0, -60.0, 0), n=5, rad=70, z=45, seed=17)
    haze_box('hz06', (-70, -200, -11), (70, 100, 60), 0.0012, aniso=0.5, col=(0.95, 0.97, 1.0))


def shot2_s06_07():
    """noon, Dec 31, 1999: Panama's flag goes up in one move. The camera rises with it: the puller and the passing ship at
    the start, the flag against the jungle hill at the end (the ship's house sliding out to the left)"""
    yc = lambda f: -78.0 - 1.45 * f / FPS                          # the stern clears the flag's line; the house stays left
    setup_1999(yc)
    st = staffs2()
    S0 = st['pa']
    az = math.radians(5.0)                                         # the view runs just west of north: image right = (cos, sin) of this
    R_ = Vector((math.cos(az), math.sin(az), 0))
    F_ = Vector((-math.sin(az), math.cos(az), 0))
    fr = list(range(N))
    W_, H_ = 3.5, 2.33
    H = ED['H']
    b0, b1 = H + 2, N - H - 6

    def ztop(f):
        t = max(0.0, min(1.0, (f - b0) / (b1 - b0)))
        return 4.25 + 6.45 * (t * 0.72 + 0.28 * smooth(t))

    def camf(f):
        u = ease_io((f - 10) / (N - 22))
        p = S0 - F_ * (11.2 - 4.1 * u) + R_ * (0.5 + 0.7 * u) + Vector((0, 0, 1.75 + 5.3 * u)) + drift(f, 0.008)
        return p, S0 + R_ * (0.75 + 0.75 * u) + Vector((0, 0, 2.75 + 6.8 * u)), 35 + 7 * u, (p - S0).to_2d().length, 5.6
    bake_camera(camf)
    AIM[:] = [tuple(S0), 2.0, (('cum2', 6, 5, 30, False), ('cum0', -24, 4, 22, True))]   # a cumulus behind the flag at the end
    fpa = flag_cloth('flag_pa', 'flag_pa.png', W_, H_, (0, 0, 0), yaw=az, amp=0.13, speed=0.12)
    fpa.data.polygons.foreach_set('use_smooth', [True] * len(fpa.data.polygons))
    fm = img_mat('flag_pa_tr', os.path.join(TEX, 'flag_pa.png'), rough=0.85, translucent=0.35)
    nt = fm.node_tree
    ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    tos = [l.to_socket for l in ti.outputs['Color'].links]
    dim = _mix(nt, ti.outputs['Color'], (0.80, 0.78, 0.74))         # (keeps the white quarters under 0.97)
    for s in tos:
        nt.links.new(dim, s)
    fpa.data.materials[0] = fm
    zp = [ztop(f) for f in fr]
    bake_vec(fpa, 'location', fr, [tuple(S0 + R_ * 0.12 + Vector((0, 0, z))) for z in zp], interp='LINEAR')
    pan = Card('panama', 1.75, seed=82, breath=(0.0, 3.0))
    foot = S0 - R_ * 0.62 + Vector((0, 0, 0.12))
    for f in fr:
        pan.set(f, PAN, ('pa2', 'pa3')[(twos(f) // 8) % 2], False, foot)
    stander('off99', OFF99, S0 - R_ * 3.2 + F_ * 1.2 + Vector((0, 0, 0.12)), 60, fr, seed=83, h=1.78)
    stander('off99b', OFF99, S0 - R_ * 2.3 + F_ * 2.6 + Vector((0, 0, 0.12)), 70, fr, seed=84, h=1.74, tint=(1.15, 1.1, 1.0))
    fist = sset(PAN)[1]['fist']
    truck = S0 + R_ * 0.1 + Vector((0, 0, 11.95))

    def fist_at(f, k):
        q = fist[pan.fr[f][0][0][1]][k]
        return pan.cell_px_world(f, q[0], q[1])

    def hd(f, dz=0.0):
        return S0 + R_ * 0.12 + Vector((0, 0, zp[f] + dz))
    for nm, a, b_ in (('a', lambda f: fist_at(f, 0), lambda f: truck - R_ * 0.2), ('b', lambda f: truck, hd),
                      ('c', lambda f: hd(f, -H_), lambda f: fist_at(f, -1))):
        rope_bake(rope_ob('hal_' + nm, 0.012, M['rope_w']), a, b_)
    LOG.append(f'flag top z: body in {zp[H]:.2f}, mid {zp[N // 2]:.2f}, body out {zp[N - H - 1]:.2f}')
    gulls((-40.0, 110.0, 0), n=3, rad=35, z=22, seed=19)
