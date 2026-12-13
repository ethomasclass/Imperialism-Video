# EP 4 SET 10: Bizoton, two miles west of Port-au-Prince, July 28, 1915, pink dusk: boats cross the bay, men step onto a
# jetty (s10_01); the column marches toward a city whose lamps are coming on (s10_02). Blender 4.1 EEVEE legacy. Run
# through ep4/tools/landing.sh. Env as set07. Kit: landing_kit.py. Metres, sea z 0.
# s10_01's +y is the jetty's own axis (it points north-west, azimuth 325: the real sun at 292 stands at 327 in this file).
# s10_02's +x is east along the shore road, the bay on the left (+y).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CAMN = os.environ.get('CAM', 's10_01')
SETN = 'set10'
ED = {}
exec(open(os.path.join(HERE, 'set10_edit.py')).read(), ED)
BAY = dict(                                                # into the light: black ships, pink sky
    elev=6.5, az=327, e=3.4, col=(1.0, 0.60, 0.38), soft=1.0, casc=160,
    sky=[(0.0, '#ffd08a'), (0.035, '#ffb183'), (0.10, '#f08f86'), (0.19, '#c9798f'), (0.32, '#8a6a96'), (0.52, '#4f5d86'), (0.9, '#2d4a6c')],
    glow='#ffcf7a', glow_k=0.55, glow_p=26, amb=((0.30, 0.33, 0.58), 0.62),
    haze='#e49a8b', hk=1500.0, haze_k=0.8, cloud=('#8d4f6d', '#c9656a', '#ffb38a'),
    sea=('#3a4a6c', '#7a6285', '#d98c8c', '#ffd9a0'), path=(327, 9, 0.55, '#ffc27e'), sea_e=0.72, sea_spec=0.0, sea_h0=200, sea_h1=2600, sea_hz=0.75,
    foam='#ffd2b4', wind=(1.2, 0.8), frond=('#3b5540', '#263f38'), wave_rot=70, bloom=0.08)
ROAD = dict(                                               # away from the light: rose hills, blue road, first lamps
    elev=14, az=62, e=1.0, col=(1.0, 0.66, 0.62), soft=3.0, casc=420,
    sky=[(0.0, '#c99aa6'), (0.06, '#e3a39e'), (0.15, '#d9959f'), (0.28, '#9a7fa6'), (0.48, '#566a94'), (0.9, '#30507a')],
    glow='#ffb9a0', glow_k=0.12, glow_p=4, glow_at=(90, 10), amb=((0.34, 0.38, 0.62), 0.80),
    haze='#a58aa6', hk=1500.0, haze_k=0.8, cloud=('#80587c', '#c47884', '#f5b09a'),
    sea=('#33466b', '#5d6590', '#b98aa0', '#ffd0ba'), sea_e=0.72, sea_spec=0.15, sea_h0=200, sea_h1=2600, sea_hz=0.7,
    foam='#e3bcc0', wind=(1.2, 0.3), frond=('#34523f', '#213c36'), wave_rot=10, bloom=0.10)
LIGHT = BAY if CAMN == 's10_01' else ROAD
exec(compile(open(os.path.join(HERE, 'landing_kit.py'), encoding='utf-8').read(), 'landing_kit.py', 'exec'), globals())


def V(*a):
    return Vector(a)


def lamp_mat():
    if 'lampmat' not in _MATS:
        m = blank_mat('lampmat')
        nt = m.node_tree
        oi = _n(nt, 'ShaderNodeObjectInfo')
        e = _n(nt, 'ShaderNodeEmission')
        nt.links.new(_mix(nt, srgb('#2c2a33'), srgb('#ffcf7d'), oi.outputs['Alpha'], 'MIX'), e.inputs['Color'])
        e.inputs['Strength'].default_value = 1.15
        nt.links.new(e.outputs[0], out_node(nt).inputs['Surface'])
        m.shadow_method = 'NONE'
        _MATS['lampmat'] = m
    return _MATS['lampmat']


def halo_mat():
    """a soft warm glow card round a lamp, driven by the object's alpha"""
    if 'halo' not in _MATS:
        m = blank_mat('puffhalo')
        nt = m.node_tree
        uv = _n(nt, 'ShaderNodeTexCoord')
        gr = _n(nt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL')
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Location'].default_value = (-1, -1, 0)
        mp.inputs['Scale'].default_value = (2, 2, 0)
        nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], gr.inputs['Vector'])
        pw = _n(nt, 'ShaderNodeMath', operation='POWER')
        nt.links.new(gr.outputs['Fac'], pw.inputs[0])
        pw.inputs[1].default_value = 2.2
        oi = _n(nt, 'ShaderNodeObjectInfo')
        mu = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
        nt.links.new(pw.outputs[0], mu.inputs[0])
        nt.links.new(oi.outputs['Alpha'], mu.inputs[1])
        e = _n(nt, 'ShaderNodeEmission')
        e.inputs['Color'].default_value = srgb('#ffc06a') + (1,)
        tr = _n(nt, 'ShaderNodeBsdfTransparent')
        mx = _n(nt, 'ShaderNodeMixShader')
        nt.links.new(mu.outputs[0], mx.inputs['Fac'])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out_node(nt).inputs['Surface'])
        m.blend_method, m.shadow_method = 'BLEND', 'NONE'
        _MATS['halo'] = m
    return _MATS['halo']


def glow(nm, c, r, alpha_fn, k=0.5):
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-r, 0, -r), (r, 0, -r), (r, 0, r), (-r, 0, r)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for j, l in enumerate(me.loops):
        ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(halo_mat())
    o = link(bpy.data.objects.new('puff_' + nm, me))
    o.location = c
    to = cam_at(N // 2) - Vector(c)
    o.rotation_euler = (0, 0, math.atan2(to.y, to.x) + PI / 2)
    bake_vec(o, 'color', FR2, [(1, 1, 1, k * alpha_fn(f)) for f in FR2], n=4, interp='LINEAR')
    return o


def dusk_bars(az, cols=None):
    """long thin cloud bars lit crimson underneath, one tall anvil far over the gulf"""
    cloud('bar0', az - 16, 6.0, 44, cols=cols, hz=0.0, squash=0.7)
    cloud('bar1', az + 17, 8.5, 40, cols=cols, hz=0.0, squash=0.7, flip=True)
    cloud('bar2', az + 2, 12.5, 52, cols=cols, hz=0.0, squash=0.8)
    cloud('bar0', az + 24, 4.0, 34, cols=cols, hz=0.2, squash=0.5, flip=True)
    cloud('bar1', az - 24, 15.5, 42, cols=cols, hz=0.0, squash=0.8)
    cloud('bar2', az - 4, 3.2, 30, cols=cols, hz=0.35, squash=0.4)


# ================================================================== rowing
def rowers(boat, tag, seed, period=3.0, kinds=MARS, pass_=4):
    """six oars, one to a thwart on alternate sides; the men sway with the stroke; passengers in bow and stern"""
    O, rp = S('wb_oar', '#c9a673', blot=0.1), random.Random(seed)
    ph = rp.uniform(0, 1)

    def phase(f):
        return (f / FPS / period + ph) % 1.0

    def sweep(f):                                                # -1 (catch, blade toward the bow) .. 1 (finish)
        t = phase(f)
        return -math.cos(PI * t / 0.42) if t < 0.42 else math.cos(PI * (t - 0.42) / 0.58)

    def dip(f):
        t = phase(f)
        return -0.16 if 0.03 < t < 0.40 else 0.10 + 0.06 * math.sin(PI * (t - 0.40) / 0.63)
    for r in range(6):
        s = 1 if r % 2 else -1
        B = Batch(f'{tag}oar{r}', seed + r, 0.0)
        B.rod((-0.95, 0, 0), (2.5, 0, 0), 0.03, O, n=6)
        B.box((2.85, 0, 0), (0.75, 0.15, 0.03), O)
        ob = B.done(boat.root)
        ob.location = (s * wb_half((WB_T[r] - 0.35) / (WB['L'] / 2)) * 0.98, WB_T[r] - 0.35, 0.84)
        a0 = 0.0 if s > 0 else PI
        rots = []
        for f in range(N):                                       # (he faces the stern: the blade goes to the bow on the recovery)
            az = -s * 0.50 * sweep(f)
            rots.append((0, -math.asin(max(-0.6, min(0.6, (dip(f) - 0.80 * 0.62) / 2.7))), a0 + az))
        bake_vec(ob, 'rotation_euler', range(N), rots, interp='LINEAR')
        rider(f'{tag}r{r}', boat, kinds[(r + seed) % len(kinds)], (-s * 0.22, WB_T[r], WB['seat'] + 0.02), 180, seed * 20 + r, sway=0.0,
              lean_fn=lambda f, b=boat: rock(b, f, 0.11 * sweep(f)))
    for j in range(pass_):
        y = (3.2, -3.35)[j % 2]
        rider(f'{tag}p{j}', boat, kinds[j % len(kinds)], ((-0.25, 0.25)[j // 2], y + (0.0 if j < 2 else 0.25), WB['seat'] + 0.1), 0, seed * 20 + 10 + j)


def rock(boat, f, a):
    """a fore-and-aft sway as seen in the plane of the card"""
    x, y, yaw = boat.at(f)
    to = cam_at(f) - V(x, y, 0)
    side = V(-to.y, to.x, 0).normalized()
    return a * side.dot(V(-math.sin(yaw), math.cos(yaw), 0))


# ================================================================== s10_01: the jetty
JZ, LZ = 1.35, 0.78
LY0, LY1 = 19.6, 24.6                                            # the low stone landing on the jetty's west side


def jetty(y0=-6.0, y1=37.0):
    rp = random.Random(3)
    B = Batch('jetty', 6, 0.12)
    st, cp = S('j_stone', '#9a8f80', blot=0.25, streak=0.2), S('j_cope', '#b3a792', blot=0.2)
    wd, pl, ir = S('pr_weed', '#3f5a3c', blot=0.3), S('pr_plank', '#a3937a', blot=0.18, facet=0.05), S('j_iron', '#6a4636', blot=0.25)
    B.box((0, (y0 + 26) / 2, JZ / 2 - 0.9), (5.7, 26 - y0, JZ + 1.6), st, tone=0.75)
    y = y0
    while y < 26:                                                # coral blocks: paving and both faces
        w = 1.15
        for k in range(5):
            x0 = -3.0 + k * 1.2
            o = 0.55 if k % 2 else 0
            if rp.random() > 0.03:
                B.box((x0 + 0.6, y + o + w / 2, JZ - 0.09 + rp.uniform(-0.015, 0.015)), (1.17, w - 0.035, 0.2), st if 0 < k < 4 else cp, tone=1 + rp.uniform(-0.15, 0.12))
        for s in (-1, 1):
            for k in range(3):
                B.box((s * 2.92, y + (0.5 if k % 2 else 0) + w / 2, 0.02 + k * 0.5), (0.35, w - 0.04, 0.47), wd if k == 0 else st, tone=1 + rp.uniform(-0.15, 0.1))
        y += w
    while y < y1:                                                # the decking at the end, on piles
        B.box((0, y + 0.14, JZ - 0.06), (6.0, 0.26, 0.12), pl)
        y += 0.29
    for yy in (27, 30.5, 34, 36.8):
        B.box((0, yy, JZ - 0.28), (6, 0.26, 0.3), pl, tone=0.7)
        for x in (-2.8, 0, 2.8):
            B.rod((x, yy, -2), (x, yy, JZ + (0.65 if abs(x) > 1 else -0.2)), 0.15, S('pr_pile', '#5f5243', blot=0.25, streak=0.2), n=8)
    for k in range(5):                                           # the low landing
        B.box((-3.65, LY0 + 0.5 + k * 1.0, LZ - 0.45), (1.1, 0.97, 0.9), st)
    for x in (0.95, 1.65):                                       # a rusted narrow-gauge rail from the old yard
        B.box((x, 10, JZ + 0.05), (0.06, 32, 0.07), ir)
    for p in ((-2.78, 8.5), (-2.78, 17.5), (-2.78, 25.6), (2.6, 13), (2.6, 21)):
        bollard(B, (p[0], p[1], JZ))
    coil(B, (-2.05, 25.4, JZ))
    B.box((2.1, 19.2, JZ + 0.6), (0.3, 0.3, 1.2), S('pr_timber', '#75624e', blot=0.2, streak=0.25), rot=0.3)     # the broken crane post
    B.beam((2.1, 19.2, JZ + 0.9), (2.5, 21.6, JZ + 0.1), 0.2, 0.2, S('pr_timber', '#75624e', blot=0.2, streak=0.25))
    cargo(B, (2.0, 24.2, JZ), 'crates', rp, 0.2, 2)
    cargo(B, (1.9, 15.6, JZ), 'barrels', rp, 0.4, 2)
    for k in range(3):                                           # crab pots
        p = V(2.15, 11.2 + k * 0.75, JZ)
        for a in range(8):
            t = 2 * PI * a / 8
            B.rod(p + V(0.3 * math.cos(t), 0.3 * math.sin(t), 0), p + V(0.24 * math.cos(t), 0.24 * math.sin(t), 0.42), 0.015, rope_m(), n=4)
        for z in (0.02, 0.2, 0.42):
            for a in range(8):
                t, u = 2 * PI * a / 8, 2 * PI * (a + 1) / 8
                r = 0.3 - 0.14 * z
                B.rod(p + V(r * math.cos(t), r * math.sin(t), z), p + V(r * math.cos(u), r * math.sin(u), z), 0.016, rope_m(), n=4)
    B.done()
    lap('jfoam', [(-3.2, y, 0) for y in range(-4, 19, 3)] + [(-4.3, 19.5, 0), (-4.35, 22, 0), (-4.3, 24.8, 0), (-3.2, 25, 0)], w=0.2, a=0.6)
    lap('jfoam2', [(3.2, y, 0) for y in range(-4, 27, 3)], w=0.2, a=0.5)


def net_rack():
    """nets drying at the left edge, dark and near"""
    B = Batch('rack', 2, 0.05)
    tb = S('fg_tb', '#3a2f2c', blot=0.1)
    n_ = S('fg_net', '#4a4140', blot=0.1)
    a, b = V(-2.82, 8.9, JZ), V(-2.90, 12.3, JZ)
    for p in (a, b):
        B.rod(p, p + V(0, 0, 1.9), 0.05, tb, n=6)
    B.rod(a + V(0, -0.3, 1.82), b + V(0, 0.4, 1.82), 0.04, tb, n=6)

    def P(u, v):
        t = u
        return a.lerp(b, t) + V(0.10 * math.sin(u * 9 + v * 3), 0, 1.80 - v * (1.35 + 0.2 * math.sin(u * 7)) - 0.14 * math.sin(PI * ((u * 4) % 1)))
    nu, nv = 26, 10
    for i in range(nu):
        for j in range(nv):
            q = P(i / nu, j / nv)
            for di in (-1, 1):
                if 0 <= i + di <= nu:
                    B.rod(q, P((i + di) / nu, (j + 1) / nv), 0.006, n_, n=3, caps=False)
    for i in range(7):
        q = P(i / 6, 0)
        B.rod(q - V(0, 0.05, 0.02), q + V(0, 0.05, -0.02), 0.045, S('cork', '#a9713f', blot=0.1), n=6)
    return B.done()


def canoe(c, yaw, L=5.2, hexc='#4b3327'):
    """a dugout canoe"""
    e = link(bpy.data.objects.new('canoe', None))
    e.location, e.rotation_euler = c, (0, 0, yaw)
    B = Batch('canoe_b', 2, 0.06)
    m, inn = S('cn' + hexc, hexc, blot=0.2), S('cni', '#7a5840', blot=0.2)
    n = 12

    def P(u, k, s, ins=0.0):
        w = 0.40 * max(0.0, 1 - abs(u) ** 3) ** 0.8
        z, f = ((0.0, 0.25), (0.16, 0.8), (0.42, 1.0))[k]
        return V(s * max(0.012, w * f - ins), u * L / 2, z + 0.26 * abs(u) ** 3)
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        for s in (-1, 1):
            for k in range(2):
                B.faces([P(a, k, s), P(b, k, s), P(b, k + 1, s), P(a, k + 1, s)], [(0, 1, 2, 3)], m)
                B.faces([P(a, k, s, 0.05), P(b, k, s, 0.05), P(b, k + 1, s, 0.04), P(a, k + 1, s, 0.04)], [(0, 1, 2, 3)], inn, tone=0.7)
            B.faces([P(a, 2, s), P(b, 2, s), P(b, 2, s, 0.05), P(a, 2, s, 0.05)], [(0, 1, 2, 3)], m, tone=1.3)
        B.faces([P(a, 0, -1), P(b, 0, -1), P(b, 0, 1), P(a, 0, 1)], [(0, 1, 2, 3)], m)
    B.box((0, 0.7, 0.32), (0.7, 0.2, 0.04), inn)
    B.rod((0.12, -1.8, 0.45), (-0.1, 0.9, 0.48), 0.025, S('wb_oar', '#c9a673', blot=0.1), n=5)
    B.done(e)
    return e


def shot_s10_01():
    """boats on pink water; men step onto the jetty and come toward us"""
    P0 = V(1.75, 5.2, JZ + 1.25)
    az = 345.0

    def camf(f):
        u = ease_io(f / (N - 1)) * 0.7 + 0.3 * f / (N - 1)
        a = math.radians(az)
        d = V(math.sin(a), math.cos(a), 0)
        p = P0 + d * 0.8 * u + V(0, 0, 0.9 * u) + drift(f, 0.012)
        return p, p + d * 60 + V(0, 0, lerp(2.4, -0.9, u)), 38, 15.0, 5.6
    bake_camera(camf)
    dusk_bars(az)
    cloud('cum2', az + 17, 0.6, 17, cols=('#b0687c', '#e08a80', '#ffc39a'), alpha=1.0, hz=0.5, squash=1.5)      # the anvil over the gulf
    sea()
    jetty()
    net_rack()
    cn = canoe((2.75, 8.9, JZ + 0.02), 0.22)
    cn.rotation_euler = (0.0, 0.16, 0.22)
    # the Washington at anchor on the gold band
    a = math.radians(353)
    c = V(math.sin(a), math.cos(a), 0) * 430 + V(P0.x, P0.y, 0)
    ws = washington('washington', (c.x, c.y, 0), math.radians(8), train=0, cage_w=0.34)
    ship_haze(ws, 3200, 0.35)
    ship_smoke('wsm', ws, n=9, period=300, rise=24, wind=(26, 10), r0=1.6, r1=8, alpha=0.55, cols=('#4d3a4c', '#8a5a66', '#d58d7f'))
    e = math.radians(333)
    c2 = V(math.sin(e), math.cos(e), 0) * 900 + V(P0.x, P0.y, 0)
    gb = VK['nashville']('eagle', (c2.x, c2.y, 0), math.radians(20), scheme='grey', smoke=0)
    ship_haze(gb, 3000, 0.6)
    bpy.context.view_layer.update()                             # her signal lamp, winking (no readable code)
    lp = Vector(VK['world_pt'](ws, (33.0, 0, 17.5)))
    wink = lambda f: 1.0 if ((f // 7) * 37 % 11) in (1, 2, 5, 7) else 0.0
    o = box('signal', lp, (0.9, 0.9, 0.9), lamp_mat())
    bake_vec(o, 'color', range(N), [(1, 1, 1, wink(f)) for f in range(N)], n=4)
    glow('sig', tuple(lp), 4.2, wink, 0.8)
    # the landing: a whaleboat bows-on; men step up, one after another, and come down the jetty
    wb = Boat('wb', lambda f: (-4.3 - 4.35, 22.1, -PI / 2), 3, amp=0.05, roll=1.3, pitch=0.5)
    whaleboat('wb', wb)

    def zf(p):
        return JZ if p.x > -2.95 else LZ if p.x < -3.15 else lerp(LZ, JZ, (p.x + 3.15) / 0.2)
    files = (-2.15, -1.55)
    t0s = [-330, -296, -258, -226, -188, -154, -116, -84, -46, -12, 26, 58, 96, 128]
    seats = [(-0.3, 5), (0.3, 5), (-0.36, 4), (0.36, 4), (-0.36, 3)]
    for i, t0 in enumerate(t0s):
        q = t0 - 24
        fx = files[i % 2]
        if t0 + 24 + (4 + 20) / 1.2 * 24 < 0:
            continue
        if q > 0:
            sx, sy = seats[max(0, i - 9)]
            rider(f'wait{i}', wb, mname(40 + i), (sx, WB_T[sy], WB['seat'] + 0.02), 0, 40 + i, frames=range(0, min(N, q)))
        nm = mname(40 + i)
        c_ = step_ashore(f'go{i}', wb, 40 + i, t0, (0.0, 3.35, 0.56), (-4.2, 22.1, LZ), LZ, [(-3.0, 22.1, 0), (fx, 21.2, 0)], queue=max(0, q), zfn=zf, speed=1.15)
        t1 = t0 + 24 + int((1.0 + math.hypot(fx + 3.0, 0.9)) / 1.15 * FPS)
        if t1 < N:
            path_walk(f'go{i}w', nm, [(fx, 21.2, JZ), (fx, -8, JZ)], 40 + i, cycle='walk', cell_len=0.40, speed=1.22, f0=max(t1, -10000), card=c_ if t1 >= 0 else None)
    for j, (sx, sy) in enumerate([(0.36, 3), (-0.36, 2), (0.36, 2), (-0.36, 1), (0.36, 1), (0.0, 0)]):
        rider(f'stay{j}', wb, mname(60 + j), (sx, WB_T[sy], WB['seat'] + 0.02), 0, 60 + j)
    wb.bake()
    live_rope('painter', lambda f: wb.pt(f, (0.0, 4.2, 0.95)), lambda f: (-2.78, 25.6, JZ + 0.3), 0.18, 0.02)
    stander('bm', BLU, (-3.45, 23.9, LZ), 250, 5)
    stander('je1', BLU, (-1.5, 34.6, JZ), 330, 6)
    stander('je2', MAR2, (1.2, 33.2, JZ), 20, 7)
    stander('je3', MAR, (0.2, 30.2, JZ), 200, 8)
    # a staff with a plain guidon is put down at the jetty's end: an arc over 10 eased frames
    foot = V(-2.2, 35.6, JZ)
    tip = lambda f: foot + (V(-1.0, -0.2, 1.4).lerp(V(0, 0, 2.9), ease_io((f - 96) / 10)))
    B = Batch('stf', 1, 0.0)
    B.rod((0, 0, 0), (0, 0, 2.95), 0.025, S('staffw', '#e8e2d2'), n=6)
    sf = B.done()
    R_, L_ = [], []
    for f in range(N):
        v = tip(f) - foot
        R_.append(tuple(v.to_track_quat('Z', 'Y').to_euler()))
        L_.append(tuple(foot + V(0, 0, 0.35 * (1 - ease_io((f - 96) / 10)))))
    bake_vec(sf, 'rotation_euler', range(N), R_, interp='LINEAR')
    bake_vec(sf, 'location', range(N), L_, interp='LINEAR')
    cloth('guidon', lambda f: tip(f) + V(0.03, 0, 0), 0.85, 0.55, ('#2f4a72', '#e9dfc8'), fly=(1, 0.4), emit=0.1)
    # more boats in a loose line back toward the ship: two under oars, a launch with a tow
    for k, (x, y, h, sp, sd) in enumerate([(-10.5, 41, 158, 1.5, 3), (-20, 78, 160, 1.5, 8)]):
        b = Boat(f'rb{k}', (lambda x, y, h, sp: lambda f: (x + math.sin(math.radians(h)) * sp * f / FPS, y + math.cos(math.radians(h)) * sp * f / FPS, -math.radians(h)))(x, y, h, sp), 5 + k, amp=0.06, roll=1.6)
        whaleboat(f'rb{k}', b, seed=4 + k, oars='none')
        rowers(b, f'rb{k}', sd, kinds=MARS)
        rider(f'rb{k}c', b, BLU, (0, -3.9, 0.56), 0, 70 + k, seated=False)
        b.bake()
        wake(f'rbw{k}', b.path, 8.6, 2.1, 10, a=0.6)
    h = 152                                                     # the launch's heading
    la = Boat('la', lambda f: (-2.0 + math.sin(math.radians(h)) * 2.0 * f / FPS, 128 + math.cos(math.radians(h)) * 2.0 * f / FPS, -math.radians(h)), 7, amp=0.05)
    launch_boat('la', la, smoke_k=2.0)
    la.bake()
    wake('law', la.path, 12.2, 2.8, 22, a=0.7)
    d = V(math.sin(math.radians(h)), math.cos(math.radians(h)), 0)
    prev, pe = la, (0, -6, 0.95)
    for k in range(2):
        bk = 13.5 + 12 * k
        b = Boat(f'tb{k}', lambda f, bk=bk: (-2.0 + d.x * (2.0 * f / FPS - bk), 128 + d.y * (2.0 * f / FPS - bk), -math.radians(h)), 15 + k, amp=0.05)
        whaleboat(f'tb{k}', b, seed=8 + k)
        for j in range(10):
            rider(f'tb{k}_{j}', b, BLU if k else mname(90 + j), (-0.36 if j % 2 else 0.36, WB_T[j // 2 + 1], WB['seat'] if not k else -0.42), 0, 90 + j + 10 * k, seated=not k)
        b.bake()
        live_rope(f'tl{k}', lambda f, p=prev, e=pe: p.pt(f, e), lambda f, b=b: b.pt(f, (0, 4.25, 0.8)), 0.4, 0.04)
        prev, pe = b, (0, -4.3, 0.75)
    ridge('gonave', [(-1500, 4200, 10), (-1150, 4200, 85), (-700, 4200, 130), (-250, 4200, 70), (100, 4200, 25)], 300, ('#8a6484', '#7d5c80'), 3, k=3500)
    birds((-34, 120, 0), 5, z=11, seed=4, kind='pelican', line=True, heading=(1, 0.2, 0), speed=1.0, size=1.1)
    haze_box('mist', (-600, 44, 0), (600, 900, 7), 0.0008, aniso=0.0, col=(1.0, 0.70, 0.66))


# ================================================================== s10_02: the road and the city
RZ = 2.0
_DR = []


def drained(m):
    """the last rose light climbs the hills: below a rising height the surface falls to blue shade"""
    if m.get('drained'):
        return m
    m['drained'] = 1
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    g = _n(nt, 'ShaderNodeNewGeometry')
    s = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Position'], s.inputs[0])
    v = _n(nt, 'ShaderNodeValue')
    for f in FR2:
        u = f / (N - 1)
        v.outputs[0].default_value = lerp(10.0, 120.0, u ** 1.3)
        v.outputs[0].keyframe_insert('default_value', frame=f)
    linear(nt)
    sb = _n(nt, 'ShaderNodeMath', operation='SUBTRACT')
    nt.links.new(s.outputs['Z'], sb.inputs[0])
    nt.links.new(v.outputs[0], sb.inputs[1])
    mr = _n(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
    nt.links.new(sb.outputs[0], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = -14.0, 26.0
    src = b.inputs['Base Color'].links[0].from_socket
    k = _mix(nt, (0.30, 0.36, 0.60), (1.35, 1.02, 0.86), mr.outputs[0], 'MIX')
    nt.links.new(_mix(nt, src, k), b.inputs['Base Color'])
    return m


def DS(name, hexc, **kw):
    """a surface of the far city and hills: drained, then hazed"""
    m = surf(name, hexc, **kw)
    if not m.get('drained'):
        drained(m)
        hazed(m)
    return m


def slope(u, r):
    """the ground under the city, in lens space: u to the right (inland), r ahead"""
    inl = max(0.0, u + 14 + 0.02 * r)
    z = RZ + 0.5 + 0.20 * inl * smooth(inl / 90) + 0.030 * max(0, r - 200) * smooth(inl / 120)
    z += (9 * math.sin(u * 0.021 + r * 0.006) + 5 * math.sin(u * 0.047 - r * 0.013)) * smooth((inl - 40) / 120)
    return z


def far_house(B, u, r, w, d, st, wall, roof, rp, lamps):
    """a galleried house of the far town, facing the lens. (u right of the road, r ahead) -> world (x = r, y = -24 - u)"""
    z = slope(u, r)
    h = 3.0 * st
    W_, R_, T_, DK = DS('fw' + wall, wall, blot=0.12, streak=0.1), DS('fr' + roof, roof, blot=0.15), DS('ft', '#e6d9c0', blot=0.08), DS('fd', '#33303a', blot=0.05)
    X, Y = r, -24 - u
    B.box((X, Y, z + h / 2 - 1.5), (d, w, h + 3), W_)
    A = [(X - d / 2 - 1.7, Y - w / 2 - 0.4, z + h - 0.3), (X - d / 2 - 1.7, Y + w / 2 + 0.4, z + h - 0.3), (X + d / 2 + 0.4, Y + w / 2 + 0.4, z + h), (X + d / 2 + 0.4, Y - w / 2 - 0.4, z + h),
         (X, Y - w * 0.22, z + h + w * 0.26), (X, Y + w * 0.22, z + h + w * 0.26)]
    B.faces(A, [(0, 1, 5, 4)], R_, tone=1.05)
    B.faces(A, [(2, 3, 4, 5)], R_, tone=0.9)
    B.faces(A, [(1, 2, 5)], R_, tone=0.95)
    B.faces(A, [(3, 0, 4)], R_, tone=1.0)
    n = max(2, int(w / 2.2))
    for s in range(st):
        for i in range(n):
            y = Y - w / 2 + (i + 0.5) * w / n
            B.box((X - d / 2 - 0.04, y, z + s * 3 + 1.25), (0.1, 0.95, 2.0), DK)
            lamps.append(V(X - d / 2 - 0.14, y, z + s * 3 + 1.25))
        if s:
            B.box((X - d / 2 - 0.8, Y, z + s * 3), (1.6, w + 0.2, 0.14), T_, tone=0.85)
            B.box((X - d / 2 - 1.5, Y, z + s * 3 + 0.9), (0.08, w + 0.1, 0.08), T_)
    for i in range(n + 1):
        B.box((X - d / 2 - 1.5, Y - w / 2 + i * w / n, z + h / 2 - 0.2), (0.14, 0.14, h), T_)


def cathedral(u, r):
    z = slope(u, r) - 1
    X, Y = r, -24 - u
    B = Batch('cath', 3, 0.05)
    W_, T_, DK, R_ = DS('ct_w', '#ecdcc0', blot=0.1, streak=0.12), DS('ct_t', '#fff0d8', blot=0.08), DS('fd', '#33303a', blot=0.05), DS('ct_r', '#9b6a60', blot=0.15)
    B.box((X + 22, Y, z + 9), (40, 17, 18), W_)
    B.faces([(X + 2, Y - 9, z + 18), (X + 2, Y + 9, z + 18), (X + 2, Y, z + 25), (X + 42, Y - 9, z + 18), (X + 42, Y + 9, z + 18), (X + 42, Y, z + 25)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], R_)
    B.faces([(X + 1.9, Y - 8.5, z + 18), (X + 1.9, Y + 8.5, z + 18), (X + 1.9, Y, z + 24.4)], [(0, 1, 2)], W_)
    B.rod((X + 1.7, Y, z + 14.5), (X + 1.9, Y, z + 14.5), 2.6, DK, n=14)
    B.arch((X + 1.75, Y, z), 4.0, 8.5, DK, along=(0, 1, 0))
    for s in (-1, 1):
        y = Y + s * 12
        for k, (w, h0, h1) in enumerate(((8.4, 0, 17), (7.6, 17, 27), (6.6, 27, 34))):
            B.box((X + 4, y, z + (h0 + h1) / 2), (w, w, h1 - h0), W_)
            B.box((X + 4, y, z + h1), (w + 0.7, w + 0.7, 0.6), T_)
            if k:
                for q in (-1, 1):
                    B.arch((X + 4 - w / 2 - 0.05, y + q * w * 0.22, z + h0 + 1.6), w * 0.26, (h1 - h0) * 0.66, DK, along=(0, 1, 0))
            else:
                B.arch((X + 4 - w / 2 - 0.05, y, z + 5), 2.2, 6, DK, along=(0, 1, 0))
        B.rod((X + 4, y, z + 34), (X + 4, y, z + 41), 3.4, R_, n=8, r2=0.2)
        B.rod((X + 4, y, z + 40), (X + 4, y, z + 43.5), 0.18, DK, n=4)
        B.box((X + 4, y, z + 42.4), (0.2, 1.5, 0.22), DK)
    B.done()


def city(lamps):
    """the waterfront, the rows climbing the slope, the cathedral; world x = ahead, y = -inland"""
    rp = random.Random(1915)
    bm = bmesh.new()                                             # the ground of the slope
    us, rs = [-60 + 24 * i for i in range(32)], [192 + 32 * i for i in range(32)]
    G = [[bm.verts.new((r, -24 - u, slope(u, r) - 0.2 if u > -24 - 0.02 * r else -3)) for u in us] for r in rs]
    for a, b in zip(G, G[1:]):
        for i in range(len(us) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm_ob('slope', bm, DS('slope_m', '#5b7446', blot=0.22, facet=0.08))
    B = Batch('town', 4, 0.09)
    walls = ('#e0cda6', '#d8b48c', '#cf9f90', '#a9b9b4', '#e8dcc0', '#c9a878', '#d7c7b0', '#b8a3a0')
    roofs = ('#a7a09a', '#8f8f92', '#a9705a', '#94857c')
    r = 205.0
    row = 0
    while r < 1050:
        u = -16 - 0.02 * r + rp.uniform(0, 8)
        lim = 190 + 0.42 * r
        while u < lim:
            w = rp.uniform(6.5, 11.5) * (1 if u < 130 else 0.8)
            dens = 0.92 if u < 60 else 0.74 if u < 170 else 0.5
            cath = abs(u - CU) < 34 and CR - 70 < r < CR + 60
            if rp.random() < dens and not cath and not (-9 < u < 7 and r < 240):
                far_house(B, u + w / 2, r + rp.uniform(-9, 9), w, rp.uniform(6, 9), 2 if rp.random() < (0.62 if u < 60 else 0.25) else 1, rp.choice(walls), rp.choice(roofs), rp, lamps)
            u += w + rp.uniform(1.2, 5.0) * (1 if u < 90 else 2.6)
        r += rp.uniform(27, 34) * (1 + r / 1600)
        row += 1
    B.done()
    for i in range(120):                                         # trees between the roofs
        r = rp.uniform(215, 1000)
        u = rp.uniform(-12, 200 + 0.45 * r)
        if abs(u - CU) < 26 and CR - 90 < r < CR + 50:
            continue
        key = ('#41603a', '#36543a')[i % 2]
        o = tree(f'ct{i}', (r, -24 - u, slope(u, r) - 0.8), rp.uniform(3.0, 5.6), i % 3, key, trunk=False)
        for s in o.material_slots:
            m = s.material
            if not m.get('drained'):
                drain_after(m)
    for i in range(26):
        r, u = rp.uniform(210, 460), rp.uniform(-16, 70)
        palm(f'cp{i}', (r, -24 - u, slope(u, r) - 0.3), i % 4, rp.uniform(0.9, 1.25), rp.uniform(0, 6.28))


CU, CR = 20.0, 430.0


def drain_after(m):
    """(already hazed): drain the colour that feeds the haze mix"""
    m['drained'] = 1
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    last = b.inputs['Base Color'].links[0].from_node
    src = last.inputs[1].links[0].from_socket
    g = _n(nt, 'ShaderNodeNewGeometry')
    s = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Position'], s.inputs[0])
    mr = _n(nt, 'ShaderNodeMapRange')
    nt.links.new(s.outputs['Z'], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = 40.0, 110.0
    nt.links.new(_mix(nt, src, _mix(nt, (0.34, 0.40, 0.62), (1.2, 0.95, 0.85), mr.outputs[0], 'MIX')), last.inputs[1])


def road():
    """pale packed earth with ruts and puddles, the sea wall and its coping, garden walls on the right"""
    rp = random.Random(8)
    er, gr, rt = S('rd_earth', '#b59f84', blot=0.2, facet=0.06), S('rd_grass', '#67804a', blot=0.2), S('rd_rut', '#8d7964', blot=0.2)
    B = Batch('road', 5, 0.07)
    xs = [40 + i * 3.2 for i in range(52)]
    prof = [(-17.9, 0.02), (-19.2, 0.03), (-20.4, -0.04), (-21.3, 0.02), (-22.4, 0.04), (-23.5, 0.02), (-24.4, -0.05), (-25.4, 0.02), (-26.4, 0.10), (-29.0, 0.35), (-40, 1.6), (-70, 3.5)]
    for a, b in zip(xs, xs[1:]):
        for k in range(len(prof) - 1):
            (y0, z0), (y1, z1) = prof[k], prof[k + 1]
            m = gr if k >= 8 or (k == 0) else rt if k in (2, 6) else er
            j = lambda x, y: 0.03 * math.sin(x * 1.7 + y * 3.1)
            B.faces([(a, y0, RZ + z0 + j(a, y0)), (b, y0, RZ + z0 + j(b, y0)), (b, y1, RZ + z1 + j(b, y1)), (a, y1, RZ + z1 + j(a, y1))], [(0, 1, 2, 3)], m)
    wl, cp, wd = S('sw_stone', '#a39384', blot=0.25, streak=0.2), S('sw_cope', '#c0b09a', blot=0.2), S('pr_weed', '#3f5a3c', blot=0.3)
    x = 40.0
    while x < 205:                                               # the sea wall: courses, a pale coping, gaps and weathering
        w = rp.uniform(1.1, 1.7)
        for k in range(5):
            B.box((x + (0.5 if k % 2 else 0) + w / 2, -17.45, -0.5 + k * 0.6), (w - 0.04, 0.55, 0.57), wd if k == 0 else wl)
        if rp.random() > 0.05:
            B.box((x + w / 2, -17.45, RZ + 0.50), (w - 0.03, 0.72, 0.18), cp, tone=1 + rp.uniform(-0.12, 0.1))
        x += w
    gw, gt = S('gw_pl', '#cdb69a', blot=0.22, streak=0.3), S('gw_cap', '#b06f58', blot=0.2)
    x = 71.0
    while x < 150:                                               # garden walls with a gate gap now and then
        L = rp.uniform(8, 13)
        B.box((x + L / 2, -29.6, RZ + 1.1), (L, 0.3, 2.0), gw)
        B.box((x + L / 2, -29.6, RZ + 2.15), (L + 0.1, 0.5, 0.14), gt)
        for q in (x, x + L):
            B.box((q, -29.6, RZ + 1.25), (0.5, 0.5, 2.4), gw, tone=1.08)
            B.box((q, -29.6, RZ + 2.52), (0.64, 0.64, 0.16), gt)
        x += L + 2.2
    B.done()
    plants('rtuft', [(rp.uniform(58, 150), rp.choice((rp.uniform(-19.1, -18.0), rp.uniform(-29.0, -26.2))), RZ + 0.05) for _ in range(150)] + [(rp.uniform(63, 76), rp.uniform(-29.2, -26.6), RZ + 0.05) for _ in range(14)], 4, '#55713f', 0.6)


def street_lamp(i, x, y, on):
    p = V(x, y, RZ)
    B = Batch(f'sl{i}', 2, 0.03)
    ir = S('sl_iron', '#2c3136', blot=0.1)
    B.rod(p, p + V(0, 0, 0.6), 0.10, ir, n=7, r2=0.06)
    B.rod(p + V(0, 0, 0.6), p + V(0, 0, 3.2), 0.045, ir, n=6)
    B.rod(p + V(0, 0, 3.62), p + V(0, 0, 3.85), 0.21, ir, n=6, r2=0.03)
    B.rod(p + V(-0.22, 0, 3.0), p + V(0.22, 0, 3.0), 0.02, ir, n=5)
    B.done()
    k = lambda f: smooth((f - on) / 9) * (1 + 0.05 * math.sin(f * 0.9 + i))
    g = cyl(f'slg{i}', tuple(p + V(0, 0, 3.22)), 0.12, 0.40, lamp_mat(), n=6, r2=0.18)
    bake_vec(g, 'color', range(N), [(1, 1, 1, min(1, k(f))) for f in range(N)], n=4, interp='LINEAR')
    glow(f'slh{i}', tuple(p + V(0, 0, 3.42)), 1.7, k, 0.65)
    L = bpy.data.lights.new(f'sll{i}', 'POINT')
    L.color, L.shadow_soft_size = (1.0, 0.66, 0.30), 0.2
    L.use_shadow = False
    o = link(bpy.data.objects.new(f'sll{i}', L))
    o.location = p + V(0, 0, 3.4)
    bake(L, 'energy', 0, range(N), [170 * k(f) for f in range(N)], 'LINEAR')


def shot_s10_02():
    """the column and the city"""
    P0 = V(58.0, -24.2, RZ + 1.40)

    def camf(f):
        u = f / (N - 1)
        e = 0.4 * u + 0.6 * smooth(u)
        p = P0 + V(0.5 * f / FPS, 0, 0.5 * e) + drift(f, 0.012)
        return p, p + V(60, 0.0, 4.0 + 0.3 * e), 46, 9.0, 5.6
    bake_camera(camf)
    dusk_bars(92)
    cloud('cum1', 72, 1.5, 24, cols=('#8a6a92', '#d18f98', '#f7bda6'), hz=0.45, squash=1.1)
    sea()
    road()
    lamps = []
    city(lamps)
    cathedral(CU, CR)
    P = lambda u, r, z: (58 + r, -24 - u, z)

    def hills(nm, r, pts, depth, hx, sd, k):
        m = ridge(nm, [P(u, r, z) for u, z in pts], depth, hx, sd, k=k, away=(1, 0), rows=7, spur=0.2)
        for s in m.material_slots:
            drain_after(s.material)
    hills('h1', 1500, ((-160, 4), (40, 60), (260, 170), (430, 150), (640, 290), (900, 380), (1300, 330)), 560, ('#5a7a48', '#3f6040'), 4, 2600)
    hills('h2', 2700, ((-900, 4), (-560, 60), (-150, 190), (260, 330), (620, 270), (1050, 520), (1700, 640), (2400, 560)), 900, ('#5f7c52', '#45654c'), 7, 3000)
    hills('h3', 4600, ((-2600, 6), (-1900, 160), (-1100, 420), (-500, 340), (200, 640), (1100, 560), (2300, 900), (3600, 820)), 1300, ('#6d8268', '#587060'), 9, 3600)
    # the set's own sun, low behind the lens: it reaches the city and the hills; the near road lies in the shade of the trees behind us
    k = sun2('sunset', 3.0, 290, 4.4, (1.0, 0.56, 0.40), shadow=True)
    k.data.use_contact_shadow = False
    k.data.shadow_cascade_max_distance = 420
    occ = box('occluder', (46, -10, 4), (0.5, 260, 12), S('tar', '#3b342e', blot=0.2))
    occ.visible_camera = False
    # lamps come on one by one: the waterfront first, then up the hill
    rp = random.Random(5)
    bpy.context.view_layer.update()
    dg, eye = bpy.context.evaluated_depsgraph_get(), cam_at(N // 2)

    def seen(p):                                                 # only windows the lens can really see
        d = p - V(0.3, 0, 0) - eye
        return not bpy.context.scene.ray_cast(dg, eye, d.normalized(), distance=d.length)[0]
    vis = [p for p in lamps if abs((p.y + 24) / (p.x - 58)) < 0.37 and seen(p)]
    rp.shuffle(vis)
    vis = sorted(vis[:64], key=lambda p: p.x + 2.5 * max(0, -p.y - 30) + rp.uniform(-90, 90))
    for i, p in enumerate(vis):
        on = -10 + (N + 2) * (i / len(vis)) ** 0.9
        s = 0.5 + p.x / 900
        o = mesh_ob(f'win{i}', [(0, -s * 0.8, -s), (0, s * 0.8, -s), (0, s * 0.8, s), (0, -s * 0.8, s)], [(0, 1, 2, 3)], lamp_mat())
        o.location = p
        kf = (lambda on, i: lambda f: smooth((f - on) / 5) * (1 + 0.06 * math.sin(f * 0.7 + i)))(on, i)
        o.hide_render = False
        bake_vec(o, 'color', range(N), [(1, 1, 1, min(1, kf(f))) for f in range(N)], n=4, interp='LINEAR')
        bake(o, 'hide_render', 0, [0, max(1, int(on))], [1 if on > 0 else 0, 0])
        glow(f'winh{i}', tuple(p - V(0.4, 0, 0)), 2.4 + p.x / 140, kf, 0.42)
    for i, (x, on) in enumerate(((84, 34), (100, 62), (120, 18), (145, 84), (172, 5))):
        street_lamp(i, x, -27.2, on)
    # palms and the tree mass on the right
    for i, (x, y, kd, s) in enumerate([(66.6, -27.3, 1, 0.9), (75.5, -28.0, 2, 1.0), (84, -27.4, 0, 1.0), (96, -28.4, 3, 1.1), (101, -27.2, 1, 0.9), (118, -28, 2, 1.1), (133, -27.5, 0, 1.1), (150, -29, 1, 1.1), (90, -33, 3, 1.2), (110, -35, 0, 1.2)]):
        palm(f'rp{i}', (x, y - 4.2, RZ + 0.4), kd, s, i * 1.9 + 0.8)
    for i, (x, y, r) in enumerate([(82, -38, 5), (95, -42, 6), (112, -44, 6), (128, -40, 5.5), (72, -38, 4.5), (146, -44, 6)]):
        tree(f'rt{i}', (x, y - 7, RZ + 1.5), r, i % 3, '#3f5a3c')
    # the column, Marines then bluejackets; the watchers, still
    z0 = lambda p: RZ + 0.03
    column('mar', [(66.4, -21.4), (66.5, -22.35)], 7, 1.5, 1.25, dirv=(1, 0), zfn=z0)
    column('blu', [(78.4, -21.4), (78.5, -22.35)], 6, 1.5, 1.25, dirv=(1, 0), zfn=z0, names=BLU, seed=3)
    of = man('side', 77, 1.78, breath=0.0)
    for f in range(N):
        p = V(72.3 + 1.25 * f / FPS, -19.9, RZ + 0.03)
        cyc = sset(MAR)[1]['walk_away']
        of.set(f, MAR, cyc[int(1.25 * f / FPS / 0.36) % 4], False, p)
    stander('wm', 'ep4_hai_woman', (75.4, -26.1, RZ + 0.08), 70, 21, cell='pa1', h=1.92)
    stander('mn', 'ep4_hai_man', (76.4, -27.1, RZ + 0.14), 80, 22, cell='pa1', h=1.72)
    turn = 24 + 62
    stander('by', 'ep4_hai_boy', (74.2, -25.5, RZ + 0.03), 80, 23, cell=lambda f: ('pa1' if f < turn else 'pa2' if f < turn + 5 else 'pa3', True), h=1.30)
    # life: cook smoke rising straight, bats, a moored schooner's masts, boats at the waterfront
    for i, (u, r) in enumerate(((58, 230), (84, 330), (-2, 290), (130, 420), (30, 520))):
        puffs(f'cook{i}', lambda f, u=u, r=r: V(r, -24 - u, slope(u, r) + 6), n=8, period=230, rise=26 + r / 25, wind=(2, 7), r0=0.7, r1=4.0 + r / 160, cols=('#7b6f8c', '#b08d9c', '#e0aaa4'), alpha=0.5, seed=i + 2)
    sch = Batch('schooner', 3, 0.05)
    hl, ms = S('sc_h', '#3a3440', blot=0.1), S('sc_m', '#5a4a48', blot=0.1)
    for c, L in (((215, 2, 0), 20), ((300, 14, 0), 24), ((180, 18, 0), 9)):
        c = V(*c)
        sch.faces([c + V(0, -L / 2, 1.6), c + V(1.8, -L / 4, 1.2), c + V(1.8, L / 4, 1.2), c + V(0, L / 2, 1.9), c + V(-1.8, L / 4, 1.2), c + V(-1.8, -L / 4, 1.2),
                   c + V(0, -L / 2.4, -0.4), c + V(1.5, -L / 4, -0.4), c + V(1.5, L / 4, -0.4), c + V(0, L / 2.3, -0.4), c + V(-1.5, L / 4, -0.4), c + V(-1.5, -L / 4, -0.4)],
                  [(0, 1, 2, 3, 4, 5), (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0)], hl)
        for yy in (-L * 0.2, L * 0.18):
            sch.rod(c + V(0, yy, 1), c + V(0, yy, L * 0.95), 0.12, ms, n=5, r2=0.05)
            sch.beam(c + V(0, yy, 2.6), c + V(0, yy - L * 0.3, 3.2), 0.12, 0.28, ms)
        sch.rod(c + V(0, L * 0.18, L * 0.9), c + V(0, L * 0.6, 2.4), 0.03, ms, n=3)
    sch.done()
    birds((78, -20, 0), 5, 9, 8.5, 7, 'bat', 1.5, 5.0)
    birds((150, 10, 0), 6, z=9, seed=4, kind='pelican', line=True, heading=(0.5, 1, 0), speed=0.7, size=1.4)
    haze_box('dusk', (110, -420, 0), (900, 60, 70), 0.0006, aniso=0.3, col=(0.95, 0.72, 0.80))


globals()['shot_' + CAMN]()
finish(amb_hue={'day': 0.655, 'night': 0.655})
