# SET 4/5 ROUND 4 overrides (Ellis: more dramatic, better light, better machines). exec'd by set04_culebra.py after
# all the round 1-3 definitions and before the shot runs: every name defined here replaces the earlier one.
SMATS = {}


def smat(name, hexc, alpha, emit=0.25):
    """a soft-edged puff card: radial alpha with a noisy edge (layered, stylised, no ball facets)"""
    if name in SMATS:
        return SMATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    out = [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0]
    uv = nt.nodes.new('ShaderNodeTexCoord')
    sub = nt.nodes.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs['UV'], sub.inputs[0])
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    nt.links.new(sub.outputs[0], ln.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5
    nz.inputs['Detail'].default_value = 3.0
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    add = nt.nodes.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    nt.links.new(uv.outputs['UV'], add.inputs[0])
    sr = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(oi.outputs['Random'], sr.inputs['X'])
    nt.links.new(oi.outputs['Random'], sr.inputs['Y'])
    nt.links.new(sr.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MULTIPLY_ADD'
    nt.links.new(nz.outputs['Fac'], mx.inputs[0])
    mx.inputs[1].default_value = 0.32
    nt.links.new(ln.outputs['Value'], mx.inputs[2])
    rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(mx.outputs[0], rp.inputs['Fac'])
    e0, e1 = rp.color_ramp.elements
    e0.position, e0.color = 0.30, (alpha, alpha, alpha, 1)
    e1.position, e1.color = 0.62, (0, 0, 0, 1)
    mid = rp.color_ramp.elements.new(0.46)
    mid.color = (alpha * 0.55, alpha * 0.55, alpha * 0.55, 1)
    col = srgb(hexc)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col + (1,)
    em.inputs['Strength'].default_value = emit
    df = nt.nodes.new('ShaderNodeBsdfDiffuse')
    df.inputs['Color'].default_value = col + (1,)
    sh = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(df.outputs[0], sh.inputs[0])
    nt.links.new(em.outputs[0], sh.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mxs = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(rp.outputs['Color'], mxs.inputs['Fac'])
    nt.links.new(tr.outputs[0], mxs.inputs[1])
    nt.links.new(sh.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    m.use_backface_culling = False
    SMATS[name] = m
    return m


PUFFM = {'smoke': ('sp_smoke', '#3d3734', 0.85, 0.05), 'steam': ('sp_steam', '#efe6da', 0.75, 0.4),
         'dust': ('sp_dust', '#e0b48a', 0.7, 0.35), 'dustd': ('sp_dustd', '#a86a48', 0.75, 0.15),
         'haze_lo': ('sp_hazelo', '#e2b88e', 0.32, 0.4), 'smoke_lo': ('sp_smokelo', '#6b625a', 0.35, 0.1)}


def soft_for(m):
    for k, v in PUFFM.items():
        if M.get(k) is m:
            return smat(*v)
    return None


def softpuff(name, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for j, l in enumerate(me.loops):
        ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = link(bpy.data.objects.new(name, me))
    c = ob.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = cam, 'TRACK_Z', 'UP_Y'
    ob.visible_shadow = False
    return ob


def puff_ob(name, m):
    sm = soft_for(m)
    return softpuff(name, sm) if sm else ico(name, (0, 0, 0), 1.0, m)


def puff_stream(name, origin_fn, frames, n=8, period=60, rise=7.0, drift=(1.5, 0.6), r0=0.35, r1=1.6, m=None, phase=0.0):
    if not LIFE:
        n = max(3, n // 2)
    fr = list(range(0, N, 2)) + [N - 1]
    for i in range(n):
        ob = puff_ob(f'{name}_{i}', m or M['smoke'])
        locs, scl = [], []
        for f in fr:
            t = ((f / period) + i / n + phase) % 1.0
            o = Vector(origin_fn(f))
            p = o + Vector((drift[0] * t * t * 2, drift[1] * t * 2, rise * (1 - (1 - t) ** 1.6)))
            r = 1.25 * (r0 + (r1 - r0) * t ** 0.7) * (1.0 if t < 0.75 else max(0.0, (1 - t) / 0.25))
            locs.append(tuple(p))
            scl.append((max(r, 0.001),) * 3)
        bake_vec(ob, 'location', fr, locs, interp='LINEAR')
        bake_vec(ob, 'scale', fr, scl, interp='LINEAR')


def burst(name, c, f0, n=14, up=16.0, spread=7.0, wind=(5.0, 2.0), r1=4.5, m=None, seed=3, fall=False, floor_z=0.0,
          toward=None, speed=0.0):
    """a one-off plume (soft cards); fall=True: solid chunks on ballistic arcs. toward: a point the cloud rolls toward"""
    rp = random.Random(seed)
    fr = list(range(0, N, 2)) + [N - 1]
    obs = []
    roll = (Vector(toward) - Vector(c)) if toward else Vector((0, 0, 0))
    roll.z = 0
    if roll.length:
        roll.normalize()
    for i in range(n):
        ob = ico(f'{name}_{i}', c, 1.0, m or M['iron2']) if fall else puff_ob(f'{name}_{i}', m or M['dust'])
        dirv = Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(0.2, 1.0))).normalized()
        hgt, delay, rr = rp.uniform(0.3, 1.0), rp.uniform(0, 10), rp.uniform(0.5, 1.0) * r1
        vz = rp.uniform(0.6, 1.0) * up
        locs, scl = [], []
        for f in fr:
            t = (f - f0 - delay) / FPS
            if t <= 0:
                locs.append(tuple(c))
                scl.append((0.001,) * 3)
                continue
            k = 1 - math.exp(-t * 2.2)
            if fall:
                p = Vector(c) + Vector((dirv.x, dirv.y, 0)) * spread * t * 0.9
                p.z = max(floor_z, c[2] + vz * t - 4.9 * t * t)
                r = rr
            else:
                p = Vector(c) + dirv * spread * k + Vector((wind[0] * t * 0.25, wind[1] * t * 0.25,
                                                          up * hgt * (1 - math.exp(-t * 0.9))))
                p += roll * speed * t
                r = 1.3 * rr * (0.25 + 0.75 * (1 - math.exp(-t * 1.6)))
            locs.append(tuple(p))
            scl.append((r, r, r * (0.8 if fall else 1.0)))
        bake_vec(ob, 'location', fr, locs, interp='LINEAR')
        bake_vec(ob, 'scale', fr, scl, interp='LINEAR')
        obs.append(ob)
    return obs


# ------------------------------------------------------------------ the locomotive, rebuilt (a 1910s ICC / Panama RR 4-4-0)
M['loco_blk'] = surf('lo_blk', '#1f1e1d', rough=0.4, spec=0.35, blot=0.10, facet=0.04)
M['loco_box'] = surf('lo_box', '#2e2c2a', rough=0.6, blot=0.18, streak=0.2)
M['loco_cab'] = surf('lo_cab', '#2f4a3a', rough=0.55, blot=0.12, joints={'axis': 'x', 'every': 0.14}, grime=0.2, grime_h=2.0)
M['lamp'] = emat('lo_lamp', '#fff1c8', 3.0)
M['coal'] = surf('lo_coal', '#141414', rough=0.7, blot=0.2, facet=0.25)


def _cylY(name, y0, y1, r, z, m, x=0.0, n=16, r2=None):
    o = cyl(name, (0, 0, 0), r, y1 - y0, m, n=n, r2=r2)
    o.location, o.rotation_euler = (x, (y0 + y1) / 2, z), (-math.pi / 2, 0, 0)
    return o


def loco(name):
    e = empty(name)
    P = lambda o: parent(o, e)
    P(box(f'{name}_frame', (0, 0.4, 1.1), (2.1, 9.4, 0.32), M['loco_blk']))
    for s_ in (-1, 1):
        P(box(f'{name}_board{s_}', (s_ * 1.18, 0.8, 1.62), (0.45, 6.2, 0.05), M['loco_blk']))
        P(box(f'{name}_rod{s_}', (s_ * 1.06, -0.6, 0.98), (0.07, 2.1, 0.14), M['rail']))
        P(box(f'{name}_mrod{s_}', (s_ * 1.08, 1.3, 1.05), (0.07, 2.6, 0.12), M['rail']))
        P(_cylY(f'{name}_cyl{s_}', 2.4, 3.5, 0.36, 1.3, M['loco_blk'], x=s_ * 1.05, n=12))
        for k in range(16):
            P(box(f'{name}_rv{s_}{k}', (s_ * 1.06, -3.6 + 0.5 * k, 1.26), (0.03, 0.05, 0.05), M['rail']))
        P(box(f'{name}_hr{s_}', (s_ * 0.92, 1.4, 2.95), (0.035, 3.6, 0.035), M['brass']))
        for k, y in enumerate((-1.6, 0.4)):
            w = cyl(f'{name}_dr{s_}{k}', (0, 0, 0), 0.78, 0.14, M['loco_blk'], n=18)
            w.location, w.rotation_euler = (s_ * 0.86, y, 1.08), (0, math.pi / 2, 0)
            P(w)
            hub = cyl(f'{name}_hub{s_}{k}', (0, 0, 0), 0.62, 0.15, M['loco_box'], n=12)
            hub.location, hub.rotation_euler = (s_ * 0.87, y, 1.08), (0, math.pi / 2, 0)
            P(hub)
        for k, y in enumerate((2.6, 3.6)):
            w = cyl(f'{name}_tw{s_}{k}', (0, 0, 0), 0.42, 0.12, M['loco_blk'], n=12)
            w.location, w.rotation_euler = (s_ * 0.74, y, 0.74), (0, math.pi / 2, 0)
            P(w)
    P(_cylY(f'{name}_boiler', -1.4, 3.0, 0.86, 2.35, M['loco_blk']))
    P(_cylY(f'{name}_smokebox', 3.0, 4.35, 0.93, 2.35, M['loco_box']))
    P(_cylY(f'{name}_door', 4.35, 4.45, 0.78, 2.35, M['loco_box'], n=16))
    P(box(f'{name}_doorbar', (0, 4.47, 2.35), (0.08, 0.04, 1.3), M['rail']))
    for k in range(4):
        P(_cylY(f'{name}_band{k}', -1.0 + 1.1 * k, -0.93 + 1.1 * k, 0.885, 2.35, M['brass' if k % 2 == 0 else 'rail']))
    P(cyl(f'{name}_stk', (0, 3.75, 3.1), 0.26, 1.0, M['loco_blk'], n=12))
    P(cyl(f'{name}_balloon', (0, 3.75, 4.1), 0.28, 0.9, M['loco_blk'], n=14, r2=0.62))     # balloon spark arrestor
    P(cyl(f'{name}_cap', (0, 3.75, 5.0), 0.64, 0.12, M['loco_box'], n=14))
    P(cyl(f'{name}_sdome', (0, 1.5, 3.05), 0.40, 0.55, M['brass'], n=14, r2=0.32))
    P(cyl(f'{name}_sdcap', (0, 1.5, 3.6), 0.30, 0.10, M['brass'], n=14, r2=0.2))
    P(cyl(f'{name}_sand', (0, 0.1, 3.05), 0.36, 0.45, M['loco_blk'], n=14, r2=0.26))
    P(box(f'{name}_byoke', (0, 2.45, 3.4), (0.5, 0.06, 0.32), M['loco_blk']))
    P(cyl(f'{name}_bell', (0, 2.45, 3.25), 0.2, 0.34, M['brass'], n=12, r2=0.1))
    P(box(f'{name}_lampbox', (0, 4.1, 3.62), (0.55, 0.62, 0.6), M['loco_blk']))
    P(box(f'{name}_lamplens', (0, 4.42, 3.6), (0.36, 0.03, 0.36), M['lamp']))
    P(cyl(f'{name}_whistle', (0.3, -1.25, 3.2), 0.06, 0.4, M['brass'], n=8))
    for k in range(7):                                # the pilot (cowcatcher): a wedge of slats
        x = -0.9 + 0.3 * k
        sl = box(f'{name}_pil{k}', (0, 0, 0), (0.08, 1.35, 0.08), M['loco_box'])
        sl.location, sl.rotation_euler = (x * 0.75, 5.05 - abs(x) * 0.35, 0.62), (math.radians(-38), 0, math.radians(-x * 18))
        P(sl)
    P(box(f'{name}_beam', (0, 4.6, 1.0), (2.2, 0.3, 0.3), M['cabred']))
    P(box(f'{name}_cab', (0, -2.7, 2.45), (2.7, 2.5, 2.3), M['loco_cab']))
    P(box(f'{name}_cabroof', (0, -2.75, 3.68), (3.1, 3.2, 0.12), M['loco_blk']))
    P(box(f'{name}_cabroof2', (0, -2.75, 3.78), (2.4, 2.9, 0.1), M['loco_blk']))
    for s_ in (-1, 1):
        P(box(f'{name}_cwin{s_}', (s_ * 1.36, -2.3, 2.95), (0.04, 0.8, 0.62), M['dark']))
        P(box(f'{name}_cwin2{s_}', (s_ * 1.36, -3.3, 2.95), (0.04, 0.5, 0.62), M['dark']))
        P(box(f'{name}_fwin{s_}', (s_ * 0.95, -1.44, 3.0), (0.5, 0.04, 0.45), M['dark']))
    e['stack'] = (0, 3.75, 5.1)
    return e


def tender(name, rp):
    e = empty(name)
    P = lambda o: parent(o, e)
    P(box(f'{name}_body', (0, 0, 2.1), (2.6, 5.0, 1.7), M['loco_cab']))
    P(box(f'{name}_frame', (0, 0, 1.15), (2.3, 5.2, 0.3), M['loco_blk']))
    P(box(f'{name}_coam', (0, 0.6, 3.05), (2.7, 3.6, 0.2), M['loco_blk']))
    for k in range(5):
        P(ico(f'{name}_coal{k}', (rp.uniform(-0.6, 0.6), 1.2 - 0.7 * k, 3.1), rp.uniform(0.6, 0.9), M['coal'], sq=(1.3, 1.0, 0.45)))
    P(cyl(f'{name}_hatch', (0, -1.7, 2.95), 0.35, 0.15, M['loco_blk'], n=10))
    wheels(name, e, [-1.7, -0.9, 0.9, 1.7], r=0.42)
    return e


_dirt_car_v1 = dirt_car


def dirt_car(name, load=1.0, rp=None):
    e = _dirt_car_v1(name, load, rp)
    parent(box(f'{name}_side2', (-1.38, 0, 1.62), (0.12, 9.6, 0.5), M['plank']), e)       # the low side board
    for s_ in (-1, 1):
        parent(box(f'{name}_end{s_}', (0, s_ * 4.75, 1.75), (2.8, 0.12, 0.8), M['plank']), e)
    for k in range(5):
        parent(box(f'{name}_st2{k}', (-1.46, -4.0 + 2 * k, 1.6), (0.1, 0.14, 0.7), M['iron2']), e)
    bpy.data.objects[e['load']].scale.x = 0.95
    return e


TEND_OFF = 7.6                       # tender centre behind the loco centre
CAR0 = TEND_OFF + 2.6 + 5.4          # first car centre behind the loco centre


def train(name, tr, y_head, ncars, loads=None, rp=None):
    rp = rp or random.Random(hash(name) & 0xffff)
    lo = loco(name + '_loco')
    td = tender(name + '_tend', rp)
    cars = [dirt_car(f'{name}_c{i}', (loads[i] if loads else rp.uniform(0.75, 1.0)), rp) for i in range(ncars)]
    T = {'tr': tr, 'loco': lo, 'tender': td, 'cars': cars}
    move_train(T, lambda f: y_head)
    return T


def move_train(T, yfn, frames=None):
    T['yfn'] = yfn
    units = [(T['loco'], 0.0), (T['tender'], -TEND_OFF)] + [(c, -(CAR0 + 10.6 * i)) for i, c in enumerate(T['cars'])]
    fr = frames or [0]
    for u, off in units:
        if len(fr) == 1:
            place_on(u, T['tr'], yfn(0) + off)
            continue
        bake_vec(u, 'location', fr, [tuple(tpath(T['tr'], yfn(f) + off)) for f in fr], interp='LINEAR')
        bake_vec(u, 'rotation_euler', fr, [(0, 0, tyaw(yfn(f) + off)) for f in fr], interp='LINEAR')


def unit_off(idx):
    return 0.0 if idx == 'loco' else -TEND_OFF if idx == 'tender' else -(CAR0 + 10.6 * idx)


def sm_loco(T, period=40, phase=0.0, n=8):
    if not LIFE:
        n = 3
    def org(f, T=T):
        y = T['yfn'](f)
        return tuple(tpath(T['tr'], y) + Matrix.Rotation(tyaw(y), 4, 'Z') @ Vector((0, 3.75, 5.1)))
    puff_stream(T['loco'].name + '_sm', org, None, n=n, period=period, rise=7, drift=(3.0, 1.2), r0=0.45, r1=2.0, phase=phase)


def rider(nm, T, idx, local, facing_rel, seed, name=WK, group=None, height=1.70):
    """a man riding a train unit (cab, car deck): foot = unit position per frame + the rotated local offset (on ones)"""
    if name == WK:
        name = wv(seed)
    c = Card(nm, height=height, tint=tintv(random.Random(seed)), seed=seed, breath=(0.0, 1.0))
    off = unit_off(idx)
    for f in range(N):
        y = T['yfn'](f) + off
        foot = tpath(T['tr'], y) + Matrix.Rotation(tyaw(y), 4, 'Z') @ Vector(local)
        face = math.degrees(-tyaw(y)) + facing_rel
        cell, fl, _ = pick(name, face, foot, cam_at(f), group)
        c.set(f, name, cell, fl, foot)
    return c


# ------------------------------------------------------------------ the shovel: a crew platform and railing, more cables
_shovel_v1 = shovel


def shovel(name, loc, yaw_deg, cab='cabred'):
    S = _shovel_v1(name, loc, yaw_deg, cab)
    tt = S['tt']
    parent(box(f'{name}_plat', (-2.15, -3.4, 0.05), (1.0, 6.4, 0.08), M['iron2']), tt)
    for k in range(6):
        parent(box(f'{name}_pp{k}', (-2.6, -6.4 + 1.2 * k, 0.55), (0.05, 0.05, 1.0), M['iron']), tt)
    parent(box(f'{name}_prail', (-2.6, -3.4, 1.05), (0.05, 6.4, 0.05), M['iron']), tt)
    tip = S['tip']
    for s_ in (-1, 1):                               # boom guy lines from the A-frame head, doubled
        aft = Vector((s_ * 0.25, -2.0, 4.4))
        v = tip - aft
        ln = box(f'{name}_guy{s_}', (0, 0, 0), (0.05, 0.05, v.length), M['iron'])
        ln.location, ln.rotation_euler = (tip + aft) / 2, v.to_track_quat('Z', 'Y').to_euler()
        parent(ln, tt)
    return S


# ------------------------------------------------------------------ light: a hot low afternoon sun raking across the Cut
def reset_sky():
    nt = world.node_tree
    for n_ in list(nt.nodes):
        if n_.type in ('VALTORGB', 'SEPXYZ', 'TEX_COORD'):
            nt.nodes.remove(n_)


def fill_rim(az_fill, el_fill, e_fill, az_rim, el_rim, e_rim):
    """a cool sky fill (no shadows) and a warm-white rim from behind the subjects (no shadows)"""
    for nm, az, el, en, col in (('fill', az_fill, el_fill, e_fill, (0.62, 0.70, 1.0)), ('rimkey', az_rim, el_rim, e_rim, (1.0, 0.93, 0.82))):
        L = bpy.data.lights.new(nm, 'SUN')
        L.energy, L.color = en, col
        L.use_shadow = False
        o = link(bpy.data.objects.new(nm, L))
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)),
                    math.sin(math.radians(el))))
        o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def setup_cut(az=195, el=30, en=7.4):
    # (look audit on r4: the 19-degree west sun left the floor and the subjects inside the west wall's shadow.) Default
    # now: a hot sun from the south-south-west at 30 degrees, almost along the Cut: the treads and the floor glow, the
    # west wall's risers fall into violet shade, a cool fill from the north-east sky and a rim from the north.
    aim_sun(el, az, en, (1.0, 0.76, 0.50))
    fill_rim(az + 180, 40, 0.22, az + 170, 12, 1.8)      # r4c: fill 0.9 -> 0.42 (the shade sat at 0.30, no darks)
    build_cut()
    rp = random.Random(17)
    for i in range(10):
        y = -60 + 55 * i + rp.uniform(-15, 15)
        o = (xc(y) + rp.uniform(-12, 12), y, rp.choice([0.5, 0.5, 9.5]))
        puff_stream(f'drift{i}', lambda f, o=o: o, None, n=7, period=160, rise=4, drift=(10, 4), r0=2.0, r1=6.5,
                    m=M['haze_lo'] if i % 3 else M['smoke_lo'], phase=rp.random())
    birds(7, (xc(60), 60, 0), 50, 70, seed=4)
    reset_sky()
    sky([(0.0, '#f6c88e'), (0.03, '#efb27c'), (0.09, '#d99a80'), (0.2, '#a98a9c'), (0.4, '#7f7aa0')], 0.52)      # r4d: 0.75 -> 0.52, the shade sat at 0.30
    haze('cut_haze', (-160, -150, -2), (160, 640, 95), 0.0022, aniso=0.55, col=(1.0, 0.78, 0.58))
    haze('floor_dust', (-40, -150, -1), (40, 640, 12), 0.0045, aniso=0.5, col=(1.0, 0.74, 0.52))
    ee.volumetric_end = 700.0
    ee.use_volumetric_shadows = True                 # god rays: the rim and the machines cut shafts in the haze


def blast(c, f0, seed=3, big=1.0):
    """dynamite: a white-hot flash, a ground shock ring of dust, debris arcs, then the plume leaning downwind"""
    fl = ico('flash', c, 1.0, M['flash'], sub=2)
    fl.visible_shadow = False
    fr = [0, f0 - 1, f0, f0 + 1, f0 + 3, f0 + 6, f0 + 7, N - 1]
    bake_vec(fl, 'scale', fr, [(0.001,) * 3, (0.001,) * 3, (4.0 * big,) * 3, (5.5 * big,) * 3, (3.0 * big,) * 3, (0.8,) * 3,
                               (0.001,) * 3, (0.001,) * 3], interp='LINEAR')
    L = bpy.data.lights.new('blast_l', 'POINT')
    L.color, L.shadow_soft_size = (1.0, 0.86, 0.62), 2.0
    lo = link(bpy.data.objects.new('blast_l', L))
    lo.location = Vector(c) + Vector((0, 0, 4))
    bake(L, 'energy', 0, fr, [0, 0, 1.2e7 * big, 8e6 * big, 2e6 * big, 2e5, 0, 0], 'LINEAR')
    rp = random.Random(seed)
    frs = list(range(0, N, 2)) + [N - 1]
    for i in range(18):                              # the shock: a ring of low dust racing out along the ground
        a = i * 2 * math.pi / 18 + rp.uniform(-0.1, 0.1)
        ob = puff_ob(f'shock{i}', M['dust'])
        locs, scl = [], []
        for f in frs:
            t = (f - f0) / FPS
            if t <= 0:
                locs.append(tuple(c))
                scl.append((0.001,) * 3)
                continue
            rr = 16 * big * (1 - math.exp(-t * 3.0))
            locs.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + 1.0 + t * 0.6))
            scl.append((2.5 * big * (0.4 + 0.6 * (1 - math.exp(-t * 2))),) * 3)
        bake_vec(ob, 'location', frs, locs, interp='LINEAR')
        bake_vec(ob, 'scale', frs, scl, interp='LINEAR')
    burst('plume', c, f0, n=30, up=26 * big, spread=6 * big, wind=(6, 3), r1=5.0 * big, m=M['dust'], seed=seed)
    burst('plume_dk', c, f0 + 2, n=14, up=14 * big, spread=4 * big, wind=(5, 2), r1=3.8 * big, m=M['dustd'], seed=seed + 1)
    burst('debris', c, f0, n=26, up=22 * big, spread=10 * big, r1=0.45 * big, m=M['iron2'], seed=seed + 2, fall=True,
          floor_z=c[2])
    haze('blast_dust', (c[0] - 25, c[1] - 25, c[2]), (c[0] + 35, c[1] + 35, c[2] + 40), 0.014, col=(1.0, 0.8, 0.6))


def shot_s04_01():
    setup_cut()
    def fn(f):                                    # a crane: from beside a shovel on the floor up over the Cut
        u = ease_io(body_t(f))
        p = Vector((xc(-56) - 9 + lerp(0, 4, u), lerp(-58, -46, u), lerp(6.0, 30, u))) + drift(f, 0.03)
        t = Vector((xc(80) + lerp(2, 3, u), lerp(80, 110, u), lerp(16, 5, u)))
        return p, t, 24, (t - p).length, 11
    bake_camera(fn)
    S1, S2, S3 = shovels_cut()
    S0 = shovel('sh0', (xc(-30) + 3.0, -30, 0), math.degrees(tyaw(-30)) + 20, cab='cabgrey')
    shovel_cycle(S0, [(0, 25, 35, 0, 1), (HH + 40, 60, 50, 0, 1), (HH + 100, 60, 50, 70, 0), (N, 20, 10, 0, 0)], list(range(N)))
    shovel_cycle(S1, [(0, 0, -8, 0, 1), (60, 0, 62, 0, 1), (110, 92, 55, 0, 1), (122, 92, 55, 75, 0), (170, 0, -8, 0, 0),
                      (230, 0, 62, 0, 1), (264, 92, 55, 0, 1)], list(range(N)))
    TA, TB, TC, TD = trains_cut()
    fr = list(range(N))
    move_train(TB, lambda f: 40 + 2.4 * f / FPS, fr)
    move_train(TC, lambda f: 200 - 1.8 * f / FPS, fr)
    for T, ph in ((TA, 0.1), (TB, 0.4), (TC, 0.7), (TD, 0.2)):
        sm_loco(T, phase=ph)
    floor_crowd()
    walker('fgw', (xc(-44) - 6, -44, 0.05), (xc(-44) + 4, -40, 0.05), 0, N - 1, seed=950)     # a tiny man under the shovel
    slide_mass(1)
    blast((xc(300) + FLOOR + 6.5, 300, 9.5), F_(5.6), seed=7, big=1.4)


def shot_s04_02():
    setup_cut()
    S1, S2, S3 = shovels_cut()
    p = S1['base'].location
    K = [(0, 0, -10, 0, 0), (HH + 6, 0, -10, 0, 0), (HH + 46, 0, 60, 0, 1), (HH + 88, 90, 52, 0, 1),
         (HH + 94, 90, 52, 80, 0), (HH + 104, 90, 52, 80, 0), (HH + 140, 10, -4, 0, 0), (N, 0, -10, 0, 0)]
    shovel_cycle(S1, K, list(range(N)))
    dz = shovel_world_dipper(S1, 90, 52)
    TA = train('ta', 'floor', dz.y + CAR0 + 10.6 * 2, 3, loads=[0.0, 0.0, 0.05])
    ld = bpy.data.objects[TA['cars'][2]['load']]
    fr = [0, HH + 95, HH + 100, HH + 112, N - 1]
    bake_vec(ld, 'scale', fr, [(0.95, 1, 0.05), (0.95, 1, 0.05), (0.95, 1, 0.5), (0.95, 1, 0.95), (0.95, 1, 0.95)], interp='LINEAR')
    burst('dropped', (dz.x, dz.y + 0.6, dz.z - 0.6), HH + 95, n=12, up=0.5, spread=1.0, r1=0.45, m=M['earth'], seed=4,
          fall=True, floor_z=2.2)
    burst('dump_dust', (dz.x, dz.y, 2.6), HH + 99, n=12, up=5, spread=3.0, wind=(2.5, 1.0), r1=1.6, m=M['dust'], seed=5)
    burst('dig_dust', (p.x + 0.3, p.y + 9.5, 0.6), HH + 20, n=8, up=3, spread=2.5, wind=(1.5, 0.5), r1=1.8, m=M['dust'], seed=6)
    TB = train('tb', 'w1', 60, 7)
    cp0 = Vector((p.x - 17.5, p.y - 9, 1.0))       # low, looking up at the shovel against the bright haze; a slow push
    cp1 = Vector((p.x - 16.0, p.y - 7.4, 1.15))
    bake_camera(lambda f: (cp0.lerp(cp1, ease_io(body_t(f))) + drift(f, 0.01), Vector((p.x - 2.5, p.y + 5, 7.0)), 22, 19, 9))
    sm_loco(TA, phase=0.3)
    sm_loco(TB, phase=0.6, n=4)
    floor_crowd(n=10, ys=(60, 260))
    M4 = Matrix.Translation(p) @ S1['base'].rotation_euler.to_matrix().to_4x4()
    stander('pitman', WK, tuple(M4 @ Vector((1.6, 4.6, 1.36))), 200, seed=91)
    stander('fireman', WK, tuple(M4 @ Vector((2.6, -6.5, 0.0))), 250, seed=94, group='pd')
    walker('w1', (p.x - 14, p.y - 2, 0.05), (p.x - 13, p.y + 8, 0.05), 0, N - 1, seed=3)
    stander('fm', GF, (p.x - 14.5, p.y + 7.0, 0.0), 60, group='pb', seed=9, height=1.76)
    worker_loop('dg1', (p.x - 8.0, p.y + 11.5, 0.0), 40, 'dig', seed=12)
    worker_loop('dg2', (p.x - 6.5, p.y + 13.0, 0.0), 30, 'dig', seed=13)
    for i in range(6):
        ico(f'fg_rock{i}', (cp0.x + 2.5 + i * 0.6, cp0.y + 1.5 + i * 0.9, 0), R.uniform(0.25, 0.5), M['grey'], sq=(1.3, 1, 0.6))


def shot_s04_03():
    setup_cut()
    k, y0 = 0, 40
    zc = (k + 1) * STEP_H
    cp = Vector((xc(y0) - (FLOOR + RISER + 1.2), y0 - 2, zc + 1.2))
    tgt = Vector((xc(300) + 8, 300, 9))
    cp = cp + Vector((0.6, 5.0, 0.25))            # r4c: 5 m closer, the diggers fill a third of the frame and more
    bake_camera(lambda f: (cp + Vector((0.2 * ease_io(body_t(f)), lerp(0, 1.6, ease_io(body_t(f))), 0)) + drift(f, 0.012),
                           tgt + Vector((-14, 0, lerp(0, 3, ease_io(body_t(f))))), 38, 9, 8))
    shovels_cut()
    TA, TB, TC, TD = trains_cut()
    sm_loco(TB, phase=0.2)
    sm_loco(TC, phase=0.5)
    floor_crowd(n=14, ys=(120, 330))
    rp = random.Random(3)
    for i, (dd, yy, kind) in enumerate([(-6.0, 10, 'dig'), (-5.2, 14, 'pick'), (-6.3, 19, 'dig'), (-4.8, 24, 'pick'),
                                        (-6.0, 30, 'dig')]):
        foot = (xc(y0 + yy) - (FLOOR + RISER + BERM) + abs(dd) * 0.4 + 0.8, y0 + yy, zc)
        worker_loop(f'dc{i}', foot, 270 + rp.uniform(-20, 20), kind, seed=40 + i)
    tripod_drill('dr_fg', (xc(y0 + 16) - (FLOOR + RISER + 4.5), y0 + 16, zc), rp)
    stander('fmn', GF, (xc(y0 + 21) - (FLOOR + RISER + 2.6), y0 + 21, zc), 20, group='pb', seed=7, height=1.76)
    blast((xc(330) + FLOOR + 6.5, 330, 9.5), F_(2.5), seed=9, big=1.4)
    for i in range(6):
        ico(f'lip{i}', (cp.x + 3.2 + i * 0.3, cp.y + 3 + i * 1.2, zc - 0.4), R.uniform(0.6, 1.1), M['red2'], sq=(1.3, 1, 0.5))


def shot_s04_04():
    setup_cut()
    yc = 88
    cp = Vector((xc(yc - 52) - 13, yc - 52, 2.0))
    tgt = Vector((xc(yc) + 9, yc, 9))
    shake = lambda f: Vector((0.05 * math.sin(f * 1.7), 0, 0.12 * math.sin(f * 0.9))) * (1 if F_(0.6) < f < F_(3.4) else 0)
    bake_camera(lambda f: (cp + Vector((0, -lerp(0, 2.5, ease_io(body_t(f))), 0)) + drift(f, 0.03) + shake(f), tgt, 24,
                           (tgt - cp).length, 11))
    S1, S2, S3 = shovels_cut()
    TA, TB, TC, TD = trains_cut()
    sm_loco(TA, phase=0.1)
    TS = train('ts', 'floor2', 120, 4, loads=[1.0, 0.6, 0.3, 1.0])
    sm_loco(TS, phase=0.5)
    f0, f1 = F_(0.3), F_(2.8)                         # big and early
    scar, tg = slide_mass(1, moving=None)
    fr = list(range(N))
    bake_vec(tg, 'location', fr, [tuple(Vector((-14, 0, -9)) * ease_io((f - f0) / (f1 - f0))) for f in fr], interp='LINEAR')
    for i in range(2):                               # cars 1-2 are buried: they tilt and sink under the mass
        c = TS['cars'][1 + i]
        r0, l0 = c.rotation_euler.copy(), c.location.copy()
        frc = [0, F_(1.6) + 6 * i, F_(2.6), N - 1]
        bake_vec(c, 'rotation_euler', frc, [tuple(r0), tuple(r0), (math.radians(-14), math.radians(6), r0.z),
                                            (math.radians(-14), math.radians(6), r0.z)])
        bake_vec(c, 'location', frc, [tuple(l0), tuple(l0), tuple(l0 + Vector((-0.8, 0, -0.9))), tuple(l0 + Vector((-0.8, 0, -0.9)))])
    rp = random.Random(11)
    for i in range(30):                              # boulders bounding ahead of the mass
        y = rp.uniform(66, 110)
        d0, d1 = rp.uniform(26, 50), rp.uniform(-6, 8)
        rk = ico(f'boulder{i}', (0, 0, 0), rp.uniform(0.5, 1.5), M['grey' if i % 3 else 'red2'])
        dl, dur = rp.uniform(0, 18), rp.uniform(36, 60)
        locs, rots = [], []
        for f in fr:
            t = max(0.0, min(1.0, (f - f0 - dl) / dur))
            dd = lerp(d0, d1, t * t)
            z = max(0.6, sum(terr_z(dd + e) for e in (-6, -3, 0, 3, 6)) / 5 + 2.5) if dd > 14 else 0.6
            locs.append((xc(y) + dd, y, z + abs(math.sin(t * 10)) * 1.5 * (1 - t)))
            rots.append((t * 11, t * 5, 0))
        bake_vec(rk, 'location', fr, locs, interp='LINEAR')
        bake_vec(rk, 'rotation_euler', fr, rots, interp='LINEAR')
    toe = (xc(yc) + 6, yc, 2.0)
    burst('slide_dust', (xc(yc) + 24, yc, 14), f0 + 6, n=26, up=10, spread=18, wind=(-3, -2), r1=5.0, m=M['dust'], seed=21)
    burst('dustwall', toe, F_(1.6), n=34, up=5, spread=10, wind=(0, 0), r1=7.0, m=M['dust'], seed=22, toward=cp, speed=7.0)
    burst('dustwall_d', toe, F_(1.9), n=14, up=3, spread=8, wind=(0, 0), r1=5.5, m=M['dustd'], seed=23, toward=cp, speed=6.0)
    hz = haze('slide_haze', (toe[0] - 25, toe[1] - 30, 0), (toe[0] + 25, toe[1] + 30, 22), 0.016, col=(1.0, 0.76, 0.55))
    if hz:
        v = (Vector(cp) - Vector(toe))
        v.z = 0
        v = v.normalized() * 22
        bake_vec(hz, 'location', [0, F_(1.6), N - 1], [tuple(hz.location), tuple(hz.location), tuple(hz.location + v)],
                 interp='LINEAR')
    for i, (y, d) in enumerate([(72, 3.0), (78, 2.0), (84, 4.0), (92, 1.5), (99, 3.5), (106, 2.5), (88, 5.5)]):
        p0 = (xc(y) + d, y, 0.02)
        fs = F_(0.9) + i * 4
        stander(f'lk{i}', WK, p0, 90, frames=range(0, fs), seed=60 + i, group=None if i % 2 else 'pd')
        walker(f'run{i}', p0, (xc(y) - 16 - i, y - 10 - i, 0.02), fs, fs + 60, seed=60 + i, phase=i, frames=range(fs, N))
    floor_crowd(n=8, ys=(140, 300))


def shot_s04_05():
    setup_cut(288, 19, 6.5)                          # the r4 reference frame keeps its low west sun
    shovels_cut()
    TA, TB, TC, TD = trains_cut()
    fr = list(range(N))
    y0, spd = 20, 2.2
    move_train(TC, lambda f: y0 + spd * f / FPS, fr)
    sm_loco(TC, period=24, phase=0.0, n=10)
    sm_loco(TB, phase=0.4, n=4)
    o, z, _, _ = TRACKS['e2']   # the east bench: in the low sun
    def fn(f):                                    # low on the berm edge ahead of the engine, drifting back as it comes on
        yh = y0 + spd * f / FPS
        p = Vector((xc(yh + 15) + o - 3.4, yh + 15 - 0.8 * f / FPS, z + 1.1)) + drift(f, 0.01)
        t = Vector((xc(yh + 1) + o + 0.2, yh + 1, z + 2.4))
        return p, t, 30, (t - p).length, 8
    bake_camera(fn)
    rider('engineer', TC, 'loco', (1.0, -2.6, 1.3), 0, seed=980, name=GF, height=1.76)
    rider('fireman', TC, 'loco', (-0.9, -3.1, 1.3), 180, seed=981)
    rider('brake1', TC, 0, (0.4, 3.6, 2.4), 20, seed=982, group='pd')
    rider('brake2', TC, 3, (-0.3, -3.8, 2.4), 160, seed=983)
    walker('bw1', (xc(y0 + 6) + o - 2.6, y0 + 6, z), (xc(y0 + 16) + o - 2.6, y0 + 16, z), 0, N - 1, seed=81)
    stander('bf', GF, (xc(y0 + 30) + o - 2.4, y0 + 30, z), 160, group='pb', seed=87, height=1.76)
    crew_on(1, 2, y0 + 34, 3, 85, drill=True)
    floor_crowd(n=10, ys=(80, 260))


# ------------------------------------------------------------------ SET 5: golden late-day light, then dusk
DUSK = CAMN == 's05_03'
M['lit_win'] = emat('pc_litwin', '#ffb45e', 2.4)
M['bulb'] = emat('pc_bulb', '#fff4dc', 8.0)


def setup_pay(dusk=False):
    if dusk:
        aim_sun(6, 262, 3.0, (1.0, 0.60, 0.34))        # (lifted after the r4 audit: both towns must read)
        fill_rim(80, 35, 0.6, 90, 10, 0.8)
    else:
        aim_sun(11, 258, 5.0, (1.0, 0.72, 0.44))
        fill_rim(80, 35, 0.6, 70, 12, 1.0)
    build_ground5()
    reset_sky()
    if dusk:
        sky([(0.0, '#f6b070'), (0.03, '#eb9a6c'), (0.08, '#c98a84'), (0.18, '#8a82a2'), (0.4, '#56608a')], 0.95)
    else:
        sky([(0.0, '#f6d7a2'), (0.04, '#efd0a2'), (0.12, '#d9cdb0'), (0.28, '#b6c2bc'), (0.5, '#9db3b8')], 0.85)
    build_paycar()
    build_towns()
    haze('pay_haze', (-260, 30, -2), (260, 420, 120), 0.0035 if dusk else 0.0028, aniso=0.5,
         col=(1.0, 0.78, 0.6) if dusk else (1.0, 0.9, 0.78))
    ee.volumetric_end = 500.0
    ee.use_ssr = True
    for nm, x in WIN.items():                        # warm light spilling from the pay windows
        L = bpy.data.lights.new(f'spill_{nm}', 'AREA')
        L.energy, L.color, L.size = 260, (1.0, 0.74, 0.42), 1.1
        o = link(bpy.data.objects.new(f'spill_{nm}', L))
        o.location = (x, CAR_Y + 0.35, 2.4)
        o.rotation_euler = look_rot(o.location, (x, CAR_Y - 3, 0.3))
    bpy.data.lights['car_lamp'].energy = 420


def yard_dressing():
    rp = random.Random(41)
    for i, (x, y) in enumerate([(-11, -5), (-10.2, -5.4), (-10.6, -4.7), (9.5, -4.2), (10.2, -4.6)]):
        box(f'crate{i}', (x, y, 0.35 + (0.7 if i == 2 else 0)), (0.8, 0.7, 0.7), M['plank'], rot=rp.uniform(-0.3, 0.3))
    e = empty('handcart', (-7.4, -7.0, 0), (0, 0, 0.5))
    parent(box('hc_bed', (0, 0, 0.75), (1.0, 1.6, 0.35), M['plank']), e)
    for s_ in (-1, 1):
        w = cyl(f'hc_w{s_}', (0, 0, 0), 0.45, 0.07, M['wood'], n=12)
        w.location, w.rotation_euler = (s_ * 0.58, 0.1, 0.45), (0, math.pi / 2, 0)
        parent(w, e)
        h = parent(box(f'hc_h{s_}', (s_ * 0.4, -1.4, 0.55), (0.06, 1.4, 0.06), M['wood']), e)
        h.rotation_euler = (math.radians(-15), 0, 0)
    o = cyl('puddle_big', (-6.0, -10.5, 0.03), 1.9, 0.02, M['puddle'], n=14)
    o.scale = (1.0, 0.5, 1.0)
    for k in range(10):                              # loose ties and a rail stacked by the siding
        box(f'lt{k}', (-17 + 0.3 * (k % 5), -6.5 - 0.25 * (k // 5), 0.08 + 0.13 * (k // 5)), (0.22, 2.4, 0.12), M['tie'], rot=1.5708)
    box('lrail', (-15.8, -7.4, 0.35), (6.0, 0.08, 0.12), M['rail'])


def shot_s05_01():
    setup_pay()
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((lerp(-10.2, -8.0, u), lerp(-14.8, -12.0, u), lerp(1.5, 1.8, u))) + drift(f, 0.01)
        t = Vector((lerp(1.0, 1.8, u), -3.6, 2.1))
        return p, t, 34, (t - p).length, 8
    bake_camera(fn)
    yard_dressing()
    pts = pay_lines()
    clerks()
    stander('s_0', WK, (pts[0][0], pts[0][1], 0.0), 0, group='pc', seed=300)


_barracks_v1 = barracks


def barracks(name, c, yaw, rp, L=26.0, W=8.5, storeys=2):
    """irregular: one or two storeys, a lean-to on one end, a rough fence; lamp-lit windows at dusk"""
    storeys = 1 if rp.random() < 0.3 else 2
    L = L * rp.uniform(0.6, 1.05)
    e = _barracks_v1(name, c, yaw, rp, L=L, W=W * rp.uniform(0.85, 1.0), storeys=storeys)
    s_ = rp.choice([-1, 1])
    parent(box(f'{name}_lean', (s_ * (L / 2 + 2.0), 0, 1.6), (4.0, W * 0.7, 2.6), M['barr2']), e)
    r = parent(box(f'{name}_leanr', (s_ * (L / 2 + 2.0), 0, 3.1), (4.6, W * 0.8, 0.08), M['tin2']), e)
    r.rotation_euler = (0, s_ * math.radians(14), 0)
    for k in range(int(L / 1.6)):
        if rp.random() < 0.15:
            continue
        parent(box(f'{name}_fen{k}', (-L / 2 + 1.6 * k, -(W / 2 + 4.5), 0.55), (0.1, 0.1, 1.1 * rp.uniform(0.7, 1.1)), M['post']), e)
    parent(box(f'{name}_fenr', (0, -(W / 2 + 4.5), 0.9), (L, 0.05, 0.06), M['post']), e)
    if DUSK:
        for ob in list(e.children):
            if '_w-1' in ob.name and rp.random() < 0.45:
                ob.data.materials.clear()
                ob.data.materials.append(M['lit_win'])
    return e


_bungalow_v1 = bungalow


def bungalow(name, c, yaw, rp):
    e = _bungalow_v1(name, c, yaw, rp)
    if DUSK:                                         # clean porch lights
        L = bpy.data.lights.new(f'{name}_porch', 'POINT')
        L.energy, L.color, L.shadow_soft_size = 140, (1.0, 0.93, 0.80), 0.1
        o = parent(link(bpy.data.objects.new(f'{name}_porch', L)), e)
        o.location = (0, -4.0, 4.2)
        parent(ico(f'{name}_bulb', (0, -4.0, 4.25), 0.12, M['bulb']), e)
        for k in range(4):
            ob = bpy.data.objects.get(f'{name}_win{k}')
            if ob and k % 2 == 0:
                ob.data.materials.clear()
                ob.data.materials.append(M['lit_win'])
    return e


def shot_s05_03():
    setup_pay(dusk=True)
    rp = random.Random(9)
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((lerp(-12, -6, u), lerp(22, 24, u), 3.0)) + drift(f, 0.02)
        t = Vector((lerp(-44, 34, u), lerp(60, 56, u), lerp(7, 5, u)))
        return p, t, 30, (t - p).length, 11
    bake_camera(fn)
    for i in range(22):
        x, y = rp.uniform(-62, -18), rp.uniform(36, 50)
        z = H5(x, y)
        if i % 4 == 0:
            walker(f'tw{i}', (x, y, z), (x + rp.choice([-1, 1]) * 7, y, H5(x + 7, y)), 0, N - 1, seed=500 + i, phase=i)
        else:
            stander(f'ts{i}', WK, (x, y, z), rp.uniform(120, 240), group=rp.choice([None, None, 'pd', 'pc']),
                    tint=tintv(rp), seed=500 + i)
    for i, (x, y, yaw) in enumerate([(-62, 52, 0.18), (-34, 50, 0.12), (-46, 68, 0.15), (-20, 66, 0.08)]):
        for k in range(2):
            lx, ly = rp.uniform(-7, 7), -(8.5 / 2 + 1.0)
            wx = x + lx * math.cos(yaw) - ly * math.sin(yaw)
            wy = y + lx * math.sin(yaw) + ly * math.cos(yaw)
            stander(f'gal{i}_{k}', WK, (wx, wy, H5(x, y) - 0.2 + 4.18), rp.uniform(150, 210), group=rp.choice([None, 'pd']),
                    tint=tintv(rp), seed=800 + 2 * i + k)
    worker_loop('gardener', (44.0, 41.0, H5(44, 41) + 0.05), 90, 'dig', seed=901)
    for i, (x, y) in enumerate([(22, 40.6), (45.5, 46.6)]):
        stander(f'porch{i}', GK if i == 0 else GF, (x + 1.5, y - 4.0, H5(x, y) + 1.5), 180, seed=600 + i, height=1.75)
    for i in range(6):
        x, y = rp.uniform(-14, 10), rp.uniform(28, 40)
        if i % 2:
            walker(f'rw{i}', (x, y, H5(x, y)), (x + 6, y + 1, H5(x + 6, y + 1)), 0, N - 1, seed=700 + i, phase=i)
        else:
            stander(f'road{i}', WK, (x, y, H5(x, y)), rp.uniform(0, 360), tint=tintv(rp), seed=700 + i)
    for i in range(2):
        palm(f'fgpalm{i}', (-18 + i * 30, 26 + i * 2), 0, 9 + i, 0.08, rp, dark=True)


# ------------------------------------------------------------------ canal round 2 art: workers B (older, cap, envelope) and C
# (young, straw hat, leaning on a shovel, coins), and the pick swing drawn WITH the pick (pe cells in every worker set)
WB, WC = 'ep4_canal_worker_b', 'ep4_canal_worker_c'
HAT.update({WB: 1.04, WC: 1.06})
CROWD = WKS[:4] + [WB] + WKS[4:] + [WC]          # ten looks; consecutive seeds never repeat a look
LOOPS = {'dig': [('pa1', 12), ('pa2', 10), ('pa3', 12), ('pa2', 6)], 'pick': [('pe1', 12), ('pe2', 2), ('pe3', 14), ('pe2', 4)]}


def wv_crowd(seed):
    return CROWD[seed % len(CROWD)]


_stander_v1 = stander


def stander(nm, name, foot, facing, frames=None, group=None, tint=(1, 1, 1), seed=0, fixed=None, height=1.70, alt=None):
    if name == WK:
        name = wv_crowd(seed)
        if name in (WB, WC):
            # B holds his pay envelope, C leans on his shovel or counts his coins; T cells otherwise
            g = {WB: 'pa', WC: 'pb' if seed % 3 else 'pa'}[name]
            group = g if group else (g if seed % 2 else None)
            if alt:
                alt = (g if alt[0] else None, alt[1], alt[2])
            height = 1.68 if name == WB else 1.72
    return _stander_v1(nm, name, foot, facing, frames, group, tint, seed, fixed, height, alt)


def worker_loop(nm, foot, facing, kind='dig', seed=0, tint=None, frames=None, speed=1.0):
    rp = random.Random(seed)
    wn = wv(seed)
    c = Card(nm, height=1.70, tint=tint or tintv(rp), seed=seed, breath=(0.0, 1.0))
    seq = [(cl, max(2, int(round(h * speed * rp.uniform(0.85, 1.2) / 2)) * 2)) for cl, h in LOOPS[kind]]
    tot = sum(h for _, h in seq)
    ph = rp.randrange(0, tot, 2)
    grp = 'pa' if kind == 'dig' else 'pe'
    for f in (frames or range(N)):
        _, fl, _ = pick(wn, facing, foot, cam_at(twos(f)), grp)
        u = (twos(f) + ph) % tot
        for cl, h in seq:
            if u < h:
                break
            u -= h
        c.set(f, wn, cl, fl, foot)
    return c


# ------------------------------------------------------------------ r4c fix round (Dec 7): the shovel's silhouette
# (r4b sheet: the house was a plain red box that merged with the red rock.) A dark green boarded house with battens, a
# cream fascia and window frames, an arched overhanging roof, a taller stack with a flared cap, and a fish-belly truss
# under the boom so it reads as a lattice from the side (Bucyrus 95-ton, the Culebra photos).
M['shcab'] = surf('cu_shcab', '#34443a', rough=0.6, blot=0.14, streak=0.12, joints={'axis': 'x', 'every': 0.16})
M['shcab2'] = surf('cu_shcab2', '#4a4640', rough=0.6, blot=0.14, streak=0.12, joints={'axis': 'x', 'every': 0.16})
M['shtrim'] = surf('cu_shtrim', '#e2d6b8', rough=0.6, blot=0.05)
_shovel_r4 = shovel


def _strut(name, a, b, w, m, par):
    v = Vector(b) - Vector(a)
    o = box(name, (0, 0, 0), (w, w, v.length), m)
    o.location, o.rotation_euler = (Vector(a) + Vector(b)) / 2, v.to_track_quat('Z', 'Y').to_euler()
    return parent(o, par)


def shovel(name, loc, yaw_deg, cab='cabred'):
    S = _shovel_r4(name, loc, yaw_deg, {'cabred': 'shcab', 'cabgrey': 'shcab2'}.get(cab, cab))
    tt = S['tt']
    rf = cyl(f'{name}_archroof', (0, 0, 0), 2.0, 8.5, M['iron'], n=20)
    rf.rotation_euler = (math.pi / 2, 0, 0)
    rf.scale = (1.0, 0.3, 1.0)
    rf.location = (0, -3.6, 3.55)
    parent(rf, tt)
    for s_ in (-1, 1):
        parent(box(f'{name}_fascia{s_}', (s_ * 1.67, -3.6, 3.36), (0.05, 7.7, 0.2), M['shtrim']), tt)
        parent(box(f'{name}_winfr{s_}', (s_ * 1.655, -4.8, 2.4), (0.05, 1.9, 1.08), M['shtrim']), tt)
        parent(box(f'{name}_sillb{s_}', (s_ * 1.67, -3.6, 0.12), (0.06, 7.7, 0.16), M['iron']), tt)
        for k in range(13):
            parent(box(f'{name}_bat{s_}{k}', (s_ * 1.665, -7.2 + 0.6 * k, 1.75), (0.04, 0.07, 3.1), M['dark']), tt)
    parent(box(f'{name}_winfrB', (0, -7.42, 2.4), (1.5, 0.05, 1.0), M['shtrim']), tt)
    parent(box(f'{name}_winB', (0, -7.44, 2.4), (1.2, 0.05, 0.75), M['dark']), tt)
    parent(cyl(f'{name}_stack2', (0, -5.6, 6.3), 0.24, 1.3, M['iron'], n=10), tt)
    parent(cyl(f'{name}_stackcap', (0, -5.6, 7.5), 0.26, 0.5, M['iron'], n=10, r2=0.5), tt)
    # the boom's fish-belly truss
    foot = Vector((0, 1.0, 0.8))
    dirb = Vector((0, math.cos(math.radians(45)), math.sin(math.radians(45))))
    nrm = Vector((0, math.sin(math.radians(45)), -math.cos(math.radians(45))))
    us = [0.6, 2.4, 4.2, 6.0, 7.8, 9.6, 11.4]
    off = [0.0, 0.55, 0.95, 1.15, 0.95, 0.55, 0.0]
    for s_ in (-1, 1):
        sx = Vector((s_ * 0.42, 0, 0))
        pts = [foot + dirb * u + nrm * (0.25 + o_) + sx for u, o_ in zip(us, off)]
        tops = [foot + dirb * u + sx for u in us]
        for k in range(6):
            _strut(f'{name}_fb{s_}{k}', pts[k], pts[k + 1], 0.1, M['iron'], tt)
            _strut(f'{name}_fbd{s_}{k}', tops[k] if k % 2 else pts[k], pts[k + 1] if k % 2 else tops[k + 1], 0.07, M['iron'], tt)
        for k in range(1, 6):
            _strut(f'{name}_fbv{s_}{k}', tops[k], pts[k], 0.07, M['iron'], tt)
    return S
