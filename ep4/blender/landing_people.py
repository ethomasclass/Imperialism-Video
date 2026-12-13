# The landings kit, part 3: Marines and bluejackets as cards (standing, riding a boat, stepping ashore, marching), birds,
# flags, the render settings and finish(). exec'd by landing_kit.py.
MAR, MAR1, MAR2, BLU = 'ep4_marine1912', 'ep4_marine1912_v1', 'ep4_marine1912_v2', 'ep4_bluejacket1912'
MARS = (MAR, MAR1, MAR2)
SEAT_K = 0.865               # the seated cells are drawn about 12 % large, and a seated man is shorter than his card
SEAT_Z = 0.335               # the seat's height above the seated card's foot, as a share of the card
_cell_k0 = cell_k


def cell_k(name, cell):
    if name.startswith('ep4_marine1912') and cell.startswith('pc'):
        return SEAT_K
    if name.startswith('ep4_marine1912') and cell.startswith('pa'):
        return 0.985
    return _cell_k0(name, cell)


for _s in MARS:
    HAT[_s] = 1.055          # the hat's crown over the bare head
HAT[BLU] = 1.02


class Man(Card):
    """a kit Card with an optional in-plane lean per frame (riders of a rolling boat)"""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.lean = {}

    def realise(self, cam_at_):
        super().realise(cam_at_)
        if self.lean:
            fr = sorted(self.fr)
            for ob in self.obs.values():
                bake_again(ob, 'rotation_euler', 1, fr, [self.lean.get(f, 0.0) for f in fr])
        return self.obs


def bake_again(idb, path, index, frames, values, interp='CONSTANT'):
    """replace an fcurve (bake() would add a second set of keys to it)"""
    act = idb.animation_data.action
    fc = act.fcurves.find(path, index=index)
    if fc:
        act.fcurves.remove(fc)
    bake(idb, path, index, frames, values, interp)


def mname(seed):
    return MARS[random.Random(seed * 7 + 3).randrange(3)]


def man(nm, seed, h=None, sil=False, breath=0.004):
    rp = random.Random(seed)
    return Man(nm, h or rp.uniform(1.67, 1.79), breath=(breath, rp.uniform(2.8, 4.2)), seed=seed + 1, sil=sil)


def stander(nm, name, foot, face, seed=0, h=None, frames=None, cell=None, flip=False, sil=False, breath=0.004):
    c = man(nm, seed, h, sil, breath)
    foot = Vector(foot)
    for f in (frames or range(N)):
        if cell:
            cc, fl = cell(f) if callable(cell) else (cell, flip)
        else:
            cc, fl, _ = pick(name, face, foot, cam_at(twos(f)))
        c.set(f, name, cc, fl, foot)
    return c


def rel_bearing(face, foot, campt):
    """signed angle from the figure's facing to the lens (as set11_kit.pick)"""
    f = Vector((math.sin(math.radians(face)), math.cos(math.radians(face))))
    cc = (Vector(campt).to_2d() - Vector(foot).to_2d()).normalized()
    return math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))


def seat_pick(face, foot, campt):
    """the seated drawing for this bearing: back, three-quarter back, profile (drawn facing image right); nearer the front
    than 90 the profile still serves (hat brim down)"""
    a = rel_bearing(face, foot, campt)
    b = abs(a)
    return ('pc3' if b > 160 else 'pc1' if b > 115 else 'pc2'), a > 0


def rider(nm, boat, name, local, face_rel, seed, seated=True, frames=None, h=None, cell=None, flip=False, sway=1.2, drop=0.0, lean_fn=None, sil=False):
    """a man in a boat: local = his seat (seated) or his feet (standing) in boat space, facing face_rel degrees from the
    bow (+ to starboard); he leans with the roll and a little on his own"""
    c = man(nm, seed, h, sil, breath=0.0)
    rp = random.Random(seed + 5)
    ph, pr = rp.uniform(0, 6.28), rp.uniform(2.4, 3.6)
    f0 = None
    for f in (frames or range(N)):
        x, y, yaw = boat.at(f)
        p = boat.pt(f, local)
        face = -math.degrees(yaw) + face_rel
        if cell:
            cc, fl = cell(f) if callable(cell) else (cell, flip)
        elif seated:
            if f0 is None:                                     # one drawing for the whole shot: a seated man doesn't flicker
                f0 = seat_pick(face, p, cam_at(N // 2))
            cc, fl = f0
        else:
            if f0 is None:
                f0 = pick(name, face, p, cam_at(N // 2))[:2]
            cc, fl = f0
        if seated and cc.startswith('pc'):
            _, _, cells = sset(name)
            p = p - Vector((0, 0, cells[cc]['h'] * card_scale(name, cc, c.height) * SEAT_Z))
        p.z -= drop
        c.set(f, name, cc, fl, p)
        to = cam_at(f) - p
        side = Vector((-to.y, to.x, 0)).normalized()
        up = boat.mat(f).to_3x3() @ Vector((0, 0, 1))
        c.lean[f] = up.dot(side) * 0.8 + math.radians(sway) * math.sin(f / FPS * 2 * PI / pr + ph) * (1 if LIFE else 0) + (lean_fn(f) if lean_fn else 0.0)
    return c


def goes_left(dirv, foot, campt):
    """True if a figure moving along dirv goes to the LEFT of the frame (the profile drawings face right)"""
    to = Vector(campt) - Vector(foot)
    right = Vector((-to.y, to.x, 0))                           # the image's right, seen from the lens
    return Vector((dirv[0], dirv[1], 0)).dot(right) < 0


def path_walk(nm, name, pts, seed, cycle='walk_side', cell_len=0.44, speed=1.15, f0=0, hold=None, h=None, zfn=None, flip=None, end=None, card=None,
              upto=None, sil=False):
    """a man walking a polyline by distance from frame f0: the drawing steps by distance, the root moves every frame.
    hold = (cell, flip) before f0; end = (cell, flip) or fn(f, p) after he arrives (None: he is gone). -> (card, f1)"""
    c = card or man(nm, seed, h, sil, breath=0.0)
    cyc = sset(name)[1][cycle]
    P_ = [Vector(p) for p in pts]
    segs = [(b - a).length for a, b in zip(P_, P_[1:])]
    tot = sum(segs)
    ph = random.Random(seed).randrange(len(cyc))
    f1 = f0 + tot / speed * FPS
    for f in range(N):
        if f < f0:
            if hold:
                c.set(f, name, hold[0], hold[1], P_[0])
            continue
        if upto is not None and f >= upto:
            break
        d = min(tot, (f - f0) / FPS * speed)
        q, i = d, 0
        while i < len(segs) - 1 and q > segs[i]:
            q -= segs[i]
            i += 1
        p = P_[i].lerp(P_[i + 1], min(1.0, q / max(1e-6, segs[i])))
        if zfn:
            p.z = zfn(p)
        if d >= tot:
            if end is not None:
                cc = end(f, p) if callable(end) else end
                c.set(f, name, cc[0], cc[1], p)
            continue
        k = int(d / cell_len + ph) % len(cyc)
        fl = flip if flip is not None else (goes_left(P_[i + 1] - P_[i], p, cam_at(f)) if cycle != 'walk_away' else False)
        c.set(f, name, cyc[k], fl, p)
    return c, f1


def column(tag, files, n, gap, speed, dirv=(0, 1), zfn=None, names=MARS, seed=1, cell_len=0.36, jit=0.05, t0=0.0):
    """a marching column seen from behind: files = [(x, y)] of the last rank, n ranks `gap` apart ahead of it; one
    cadence, ranks and files in opposite phase, pace and height jittered (2 %)"""
    d = Vector((dirv[0], dirv[1], 0)).normalized()
    s = Vector((d.y, -d.x, 0))
    out = []
    for r in range(n):
        for j, (bx, by) in enumerate(files):
            rp = random.Random(seed * 1000 + r * 10 + j)
            nm = names if isinstance(names, str) else names[(r * 2 + j + rp.randrange(2)) % len(names)]
            c = man(f'{tag}{r}_{j}', rp.randrange(9999), breath=0.0)
            cyc = sset(nm)[1]['walk_away']
            o = Vector((bx, by, 0)) + s * rp.uniform(-jit, jit) + d * (r * gap + rp.uniform(-0.12, 0.12))
            k_ = 1 + rp.uniform(-0.02, 0.02)
            ph = 2 * ((r + j) % 2) + rp.uniform(0, 0.5)
            for f in range(N):
                q = speed * k_ * (f / FPS + t0)
                p = o + d * q
                a = q / cell_len + ph
                i = int(a) % len(cyc)
                w = math.sin(PI * a / 2)                        # the shoulders roll 2 cm; the passing pose rises 2 cm
                p = p + s * 0.018 * w
                p.z = (zfn(p) if zfn else 0.0) + 0.016 * (0.5 + 0.5 * math.cos(PI * a))
                c.set(f, nm, cyc[i], False, p)
            out.append(c)
    return out


def step_ashore(tag, boat, seed, t0, bow, edge, zstage, path, queue=0, zfn=None, speed=1.1, ch=8, end=None, name=None):
    """one man leaves a boat lying bows-on to a landing: he stands in the bow (bow = his foot point in boat space), lifts
    his leading foot (pa1), steps (pa2), lands with bent knees (pa3; the boat dips), then walks `path` (world points).
    edge = the world point on the landing's lip. All three drawings are profile: stage it straight across the frame"""
    nm = name or mname(seed)
    c = man(tag, seed, breath=0.0)
    edge = Vector(edge)
    b0 = boat.pt(t0, bow)
    dv = Vector((edge.x - b0.x, edge.y - b0.y, 0))
    fl = goes_left(dv, b0, cam_at(min(t0, N - 1)))
    land = edge + dv.normalized() * 0.34
    land.z = zstage
    for f in range(max(0, queue), min(N, t0)):
        c.set(f, nm, 's090', fl, boat.pt(f, bow))
    for f in range(max(0, t0), min(N, t0 + 3 * ch)):
        g = f - t0
        if g < ch:
            c.set(f, nm, 'pa1', fl, boat.pt(f, bow) + dv * 0.04)
        elif g < 2 * ch:
            p = b0.lerp(land, 0.66 + 0.14 * (g - ch) / ch)
            p.z = max(zstage, b0.z + 0.25) + 0.02
            c.set(f, nm, 'pa2', fl, p)
        else:
            c.set(f, nm, 'pa3', fl, land)
    boat.kicks.append((t0 + ch, 0.055, 1.3))
    if t0 + 3 * ch < N:
        path_walk(tag, nm, [land] + [Vector(p) for p in path], seed, f0=t0 + 3 * ch, card=c, speed=speed, zfn=zfn, end=end)
    return c


# ================================================================== birds
def birds(c, n=6, rad=40, z=25, seed=3, kind='gull', size=1.0, speed=1.0, line=False, heading=None, rise=0.0, f0=0):
    """gulls wheeling, pelicans gliding in a line, frigate birds high, pigeons bursting up, bats: bent-winged flat shapes"""
    if not LIFE:
        return
    rp = random.Random(seed)
    col = {'gull': '#efece2', 'pelican': '#8f8a7e', 'frigate': '#2c2c30', 'pigeon': '#8b8f96', 'bat': '#231f2a'}[kind]
    m = S('bird_' + kind, col, blot=0.0, facet=0.0)
    w = size * {'gull': 0.62, 'pelican': 1.05, 'frigate': 1.1, 'pigeon': 0.35, 'bat': 0.2}[kind]
    bod = {'pelican': 0.75}.get(kind, 0.42) * size
    rate = {'gull': 9, 'pelican': 7, 'frigate': 3, 'pigeon': 16, 'bat': 16}[kind]
    hd = Vector(heading or (1, 0, 0)).normalized()
    sd = Vector((hd.y, -hd.x, 0))
    for i in range(n):
        root = link(bpy.data.objects.new(f'bird{seed}_{i}', None))
        wings = []
        for s in (-1, 1):
            o = mesh_ob(f'bird{seed}_{i}w{s}', [(0, 0.16 * w, 0), (0, -0.14 * w, 0), (s * w * 0.5, 0.20 * w, 0.12 * w), (s * w * 0.5, -0.10 * w, 0.12 * w), (s * w * 1.1, -0.05 * w, 0.02 * w)],
                        [(0, 1, 3, 2), (2, 3, 4)], m)
            o.parent = root
            wings.append(o)
        b = mesh_ob(f'bird{seed}_{i}b', [(0, bod * 0.7, 0.02), (0.06 * w, 0, 0), (-0.06 * w, 0, 0), (0, -bod * 0.6, 0), (0, 0, -0.07 * w)], [(0, 1, 4), (0, 4, 2), (1, 3, 4), (2, 4, 3), (0, 2, 3, 1)], m)
        b.parent = root
        ph, r_, sp, zz = rp.uniform(0, 6.28), rad * rp.uniform(0.6, 1.2), speed * rp.uniform(0.10, 0.16), z * rp.uniform(0.85, 1.2)
        L, R_, W1, W2 = [], [], [], []
        for f in range(N):
            t = f / FPS
            if line:
                p = Vector(c) + hd * (speed * 7.5 * t - i * 2.6 * size) + sd * (i * 1.1 * size) + Vector((0, 0, z + 0.25 * math.sin(t * 1.3 - i * 0.5)))
                yaw, bank = math.atan2(hd.y, hd.x) - PI / 2, 0.0
            elif rise:
                u = max(0.0, t - f0 / FPS - i * 0.05)
                g = ph / 6.28
                p = Vector(c) + sd * (rad * (g - 0.5) * 2 * (0.2 + 0.5 * u)) + hd * (speed * 5 * u * (0.7 + 0.6 * g)) + Vector((0, 0, z + rise * (1 - math.exp(-u * 1.3)) * (0.6 + 0.7 * g)))
                yaw, bank = math.atan2(hd.y, hd.x) - PI / 2 + (g - 0.5), 0.0
            else:
                a = ph + sp * t * 2
                p = Vector(c) + Vector((math.cos(a) * r_, math.sin(a) * r_ * 0.6, zz + 1.4 * math.sin(t * 0.8 + ph)))
                yaw, bank = a, -0.28
            on = 1.0 if kind in ('bat', 'pigeon') else smooth(math.sin(t * 1.1 + ph - i * 0.35) * 2)
            if rise and f < f0:
                on = 0.0
            ang = 0.12 + 0.55 * math.sin(t * rate - i * 0.6) * on
            L.append(tuple(p))
            R_.append((0, bank, yaw))
            W1.append(ang)
            W2.append(-ang)
        bake_vec(root, 'location', range(N), L, interp='LINEAR')
        bake_vec(root, 'rotation_euler', range(N), R_, interp='LINEAR')
        bake(wings[0], 'rotation_euler', 1, range(N), W1, 'LINEAR')
        bake(wings[1], 'rotation_euler', 1, range(N), W2, 'LINEAR')


# ================================================================== flags of plain bands
def cloth(name, hoist_top, w, h, stripes, fly=(1, 0), axis='h', emblem=None, amp=0.10, speed=3.2, emit=0.12, hz=True):
    """a flag with a live wave: stripes = hexes (top to bottom for axis 'h', hoist to fly for 'v'); emblem = (hex, half
    width, half height) as shares: a plain dot of a coat of arms. hoist_top = a point, or fn(f) for a moving staff"""
    nx, nz = 18, (3 * len(stripes) if axis == 'h' else 9)
    d = Vector((fly[0], fly[1], 0)).normalized()
    s_ = Vector((-d.y, d.x, 0))
    fs, mi = [], []
    for i in range(nx):
        for j in range(nz):
            a = i * (nz + 1) + j
            fs.append((a, a + nz + 1, a + nz + 2, a + 1))
            k = (j * len(stripes)) // nz if axis == 'h' else (i * len(stripes)) // nx
            if emblem and abs((i + 0.5) / nx - 0.5) < emblem[1] and abs((j + 0.5) / nz - 0.5) < emblem[2]:
                k = len(stripes)
            mi.append(k)

    def shape(f):
        out = []
        for i in range(nx + 1):
            u = i / nx
            for j in range(nz + 1):
                v = j / nz
                wv = amp * w * u ** 0.8 * math.sin(u * 7.5 - f / FPS * speed * 2 + v * 0.7)
                p = d * (u * w * 0.97) + s_ * wv - Vector((0, 0, v * h + 0.10 * w * u * u + 0.02 * w * math.sin(u * 9 - f / FPS * 5)))
                out.append(tuple(p))
        return out
    me = bpy.data.meshes.new(name)
    me.from_pydata(shape(0), [], fs)
    for hx in list(stripes) + ([emblem[0]] if emblem else []):
        m = surf('flag' + hx, hx, blot=0.03, facet=0.0, rough=0.9)
        if not m.get('hazed'):
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Emission Color'].default_value = srgb(hx) + (1,)
            b.inputs['Emission Strength'].default_value = emit
            if hz:
                hazed(m)
        me.materials.append(m)
    for p, k in zip(me.polygons, mi):
        p.material_index = k
    ob = link(bpy.data.objects.new(name, me))
    if callable(hoist_top):
        bake_vec(ob, 'location', range(N), [tuple(hoist_top(f)) for f in range(N)], interp='LINEAR')
    else:
        ob.location = hoist_top
    if LIFE:
        ob.shape_key_add(name='b')
        for q, f in enumerate(range(0, N + 3, 3)):
            k = ob.shape_key_add(name=f'k{q}')
            k.data.foreach_set('co', [c for p in shape(f) for c in p])
            for g, v in ((f - 3, 0.0), (f, 1.0), (f + 3, 0.0)):
                k.value = v
                k.keyframe_insert('value', frame=g)
        linear(me.shape_keys)
    return ob


# ================================================================== render
ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 1.6, 1.4
ee.use_soft_shadows = True
ee.shadow_cube_size, ee.shadow_cascade_size = '1024', '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, LIGHT.get('bloom', 0.06), 5.0
ee.use_volumetric_lights = ee.use_volumetric_shadows = True
ee.volumetric_tile_size, ee.volumetric_samples = '4', 48
ee.volumetric_start, ee.volumetric_end = 0.5, LIGHT.get('vol_end', 400.0)
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'


def keyed_swaps(card):
    prev = None
    for f in sorted(card.fr):
        k = tuple(s[0] for s in card.fr[f])
        if prev is not None and k != prev:
            SWAPS.add(f)
        prev = k


def finish(look=('cardlight', 'levels', 'rim', 'contact', 'grade', 'key'), mood='day', **lp):
    tag = SETN.upper()
    for c in CARDS:
        c.realise(cam_at)
        if MODE == 'move':
            keyed_swaps(c)
    print(tag, CAMN, 'frames', N, 'cards', len(CARDS), 'objects', len(bpy.data.objects), 'puffs', PUFF_N[0], flush=True)
    for l in LOG:
        print(tag, 'LOG', l, flush=True)
    lv = bpy.app.driver_namespace.get('look_v2')
    if lv and os.environ.get('LOOK_V2', 'all'):
        lv['enable'](list(look), mood=mood, **lp)
    if os.environ.get('GREY'):                                  # blocking: every solid surface in plain grey
        g = bpy.data.materials.new('grey')
        for o in bpy.data.objects:
            if o.type == 'MESH' and not o.name.startswith(('card_', 'cloud', 'puff', 'sea')):
                for s in o.material_slots:
                    if s.material and s.material.blend_method == 'OPAQUE' and not s.material.name.startswith('hz_'):
                        s.material = g
    globals().update(TAG=tag, PF_FRAMES=[ED['H'], N - ED['H'] - 1])
    exec(compile(open(os.path.join(HERE, 'preflight_cam.py'), encoding='utf-8').read(), 'preflight_cam.py', 'exec'), globals())
    os.makedirs(OUT, exist_ok=True)
    base = ee.taa_render_samples
    swap_s = int(os.environ.get('SWAP_SAMPLES', max(48, base)))
    few = len(SWAPS) < N * 0.4                                  # (a marching column swaps on every frame: no point)

    def render_frame(f, path):
        sc.frame_set(f)
        ee.taa_render_samples = swap_s if (MODE == 'move' and few and f in SWAPS) else base
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    t0 = time.time()
    if MODE == 'still':
        fr = os.environ.get('FRAMES')
        for f in ([int(x) for x in fr.split(',')] if fr else [ED['H'], N - ED['H'] - 1]):
            render_frame(min(f, N - 1), os.path.join(OUT, f'{SETN}_{CAMN}_f{f:03d}.png'))
    else:
        d = os.path.join(OUT, CAMN)
        os.makedirs(d, exist_ok=True)
        for f in range(0, N, int(os.environ.get('STEP', '1'))):
            p = os.path.join(d, f'{f:04d}.png')
            if os.path.exists(p) and os.path.getsize(p) > 0 and not os.environ.get('FORCE'):
                continue
            render_frame(f, p)
    print(tag, 'done', CAMN, round(time.time() - t0), 's', flush=True)
