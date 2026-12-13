# Ep 4 SET 1: USS Oregon (BB-3, Indiana class) as she was in April 1898: peacetime WHITE AND BUFF, two funnels close
# together in line, ONE military mast forward with two fighting tops, a very low flush deck, a ram bow, two big twin
# 13-inch turrets fore and aft, four twin 8-inch turrets high at the corners of the superstructure. Geometry reference:
# <P>/ep4/img/archival/ch01_uss_oregon_new_york_1898.jpg. The approach and the part list follow ep3/blender/ch45.py's
# cruiser() (plating with strakes and streaks, portholes, funnels, cowls, boats, rails, turrets, rigging); the hull is new.
# exec'd into the scene's globals after set11_kit.py (expects link, srgb, _n, _mix, _ramp, emat, img_mat).
# NOTE: ep4/blender/vehicles_kit.py was still being written when this was built; swap oregon() for the kit's ship later.
#   root, info = oregon('oregon', PAINT='white')     local axes: bow +x, port +y, waterline z 0, origin amidships
import zlib

PAINTS = {
    'white': dict(hull='#e8e3d4', boot='#7c2e25', deck='#63584a', upper='#c9a45c', funnel='#cda75e', ftop='#201f1e',
                  mast='#c19b56', turret='#e4dfd0', gun='#2a2928', boat='#ece7d9', canvas='#b5aa8f', dark='#1f1e1d',
                  streak='#6f6558', rust='#8a4a2c', gilt='#c9a13e', port='#161718', rope='#2b2826', brass='#b08a3a'),
    'grey': dict(hull='#8b9197', boot='#6f352b', deck='#6a655c', upper='#868c92', funnel='#858b91', ftop='#242322',
                 mast='#7b8188', turret='#8a9096', gun='#3d4044', boat='#959ba1', canvas='#8f8c80', dark='#1f1e1d',
                 streak='#5c5a56', rust='#7a4a30', gilt='#8b9197', port='#161718', rope='#2b2826', brass='#8a7a4a'),
}
_SM = {}


def shipmat(key, hexc, rough=0.7, spec=0.15, streak=0.0, grime=0.0, seams=None, planks=None, blot=0.07, wet=False):
    """a painted steel / wood surface in OBJECT space (the ship moves: world-space textures would swim): blotches, vertical
    coal-and-salt streaks, a grimed band at the waterline, plate seams (strake height, butt length), deck planks"""
    if key in _SM:
        return _SM[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = spec
    tc = _n(nt, 'ShaderNodeTexCoord')
    P = tc.outputs['Object']
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(P, sep.inputs[0])
    col = _n(nt, 'ShaderNodeRGB')
    col.outputs[0].default_value = srgb(hexc) + (1,)
    out = col.outputs[0]
    if blot:
        for sc_, amt in ((0.22, 1.0), (1.3, 0.7), (5.0, 0.4)):
            no = _n(nt, 'ShaderNodeTexNoise')
            no.inputs['Scale'].default_value = sc_
            no.inputs['Detail'].default_value = 3.0
            nt.links.new(P, no.inputs['Vector'])
            out = _mix(nt, out, _ramp(nt, no.outputs['Fac'], [(0.35, (1 - blot * amt,) * 3), (0.65, (1 + blot * amt * 0.5,) * 3)]))
    if seams:
        for ax, every in (('Z', seams[0]), ('X', seams[1])):
            wr = _n(nt, 'ShaderNodeMath', operation='WRAP')
            nt.links.new(sep.outputs[ax], wr.inputs[0])
            wr.inputs[1].default_value, wr.inputs[2].default_value = 0.0, every
            out = _mix(nt, out, _ramp(nt, wr.outputs[0], [(0.0, (0.80,) * 3), (0.035 / every, (1.0,) * 3)]))
    if planks:
        wr = _n(nt, 'ShaderNodeMath', operation='WRAP')
        nt.links.new(sep.outputs['Y'], wr.inputs[0])
        wr.inputs[1].default_value, wr.inputs[2].default_value = 0.0, planks
        out = _mix(nt, out, _ramp(nt, wr.outputs[0], [(0.0, (0.62,) * 3), (0.018 / planks, (1.0,) * 3)]))
        wv = _n(nt, 'ShaderNodeTexNoise')
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.5, 9.0, 1.0)
        nt.links.new(P, mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], wv.inputs['Vector'])
        out = _mix(nt, out, _ramp(nt, wv.outputs['Fac'], [(0.3, (0.82,) * 3), (0.7, (1.12,) * 3)]))
    if streak:
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (2.4, 2.4, 0.09)
        nt.links.new(P, mp.inputs['Vector'])
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = 3.0
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        f = _ramp(nt, no.outputs['Fac'], [(0.50, (1.0,) * 3), (0.66, (1 - streak, 1 - streak * 1.06, 1 - streak * 1.16))])
        out = _mix(nt, out, f)
    if grime:
        f = _ramp(nt, sep.outputs['Z'], [(0.0, (1 - grime, 1 - grime * 0.96, 1 - grime * 0.9)), (1.0, (1.0,) * 3)])
        f.node.color_ramp.elements[0].position, f.node.color_ramp.elements[1].position = 0.0, 1.0
        zz = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
        nt.links.new(sep.outputs['Z'], zz.inputs[0])
        zz.inputs[1].default_value, zz.inputs[2].default_value = 1.0 / 2.2, 0.1
        nt.links.new(zz.outputs[0], f.node.inputs[0])
        out = _mix(nt, out, f)
    nt.links.new(out, b.inputs['Base Color'])
    _SM[key] = m
    return m


class SB:
    """a mesh builder: boxes, cylinders between points, oval drums, polygons, tubes; one object, a slot per material"""

    def __init__(self):
        self.v, self.f, self.mi, self.mats = [], [], [], []

    def _m(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def poly(self, vs, fs, m):
        o = len(self.v)
        self.v += [tuple(v) for v in vs]
        k = self._m(m)
        for f in fs:
            self.f.append(tuple(o + i for i in f))
            self.mi.append(k)

    def box(self, x0, y0, z0, x1, y1, z1, m):
        vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.poly(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)

    def cyl(self, p0, p1, r0, r1, m, n=8, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.95 else Vector((1, 0, 0))
        a = ax.cross(up).normalized()
        b = ax.cross(a)
        vs = []
        for p, r in ((p0, r0), (p1, r1)):
            for i in range(n):
                t = 2 * math.pi * i / n
                vs.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        self.poly(vs, fs, m)

    def ocyl(self, cx, cy, z0, z1, rx, ry, m, n=14, taper=1.0, caps=True):
        vs = []
        for z, k in ((z0, 1.0), (z1, taper)):
            for i in range(n):
                t = 2 * math.pi * i / n
                vs.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t), z))
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        self.poly(vs, fs, m)

    def tube(self, pts, r, m, n=6):
        for a, b in zip(pts, pts[1:]):
            self.cyl(a, b, r, r, m, n=n, caps=True)

    def build(self, name, parent=None, smooth=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', self.mi)
        me.update()
        ob = link(bpy.data.objects.new(name, me))
        ob.parent = parent
        return ob


def oregon(name='oregon', PAINT='white', flag=True):
    C = PAINTS[PAINT]
    Mh = shipmat(f'or_hull_{PAINT}', C['hull'], rough=0.55, spec=0.3, streak=0.42, grime=0.4, seams=(1.3, 7.3), blot=0.06)
    Mt = shipmat(f'or_turret_{PAINT}', C['turret'], rough=0.45, spec=0.4, streak=0.25, seams=(1.15, 3.1), blot=0.06)
    Mb = shipmat(f'or_boot_{PAINT}', C['boot'], rough=0.6, spec=0.2, blot=0.14)
    Md = shipmat(f'or_deck_{PAINT}', C['deck'], rough=0.3, spec=0.5, planks=0.16, blot=0.10)
    Mu = shipmat(f'or_upper_{PAINT}', C['upper'], rough=0.6, spec=0.2, streak=0.3, seams=(1.2, 2.4), blot=0.07)
    Mf = shipmat(f'or_funnel_{PAINT}', C['funnel'], rough=0.55, spec=0.25, streak=0.35, seams=(2.4, 50.0), blot=0.08)
    Mm = shipmat(f'or_mast_{PAINT}', C['mast'], rough=0.6, spec=0.2, streak=0.2, blot=0.06)
    Mk = shipmat('or_dark', C['dark'], rough=0.6, spec=0.2, blot=0.1)
    Mg = shipmat('or_gun', C['gun'], rough=0.4, spec=0.5, blot=0.08)
    Mft = shipmat('or_ftop', C['ftop'], rough=0.8, spec=0.05, blot=0.1)
    Mbo = shipmat(f'or_boat_{PAINT}', C['boat'], rough=0.6, blot=0.06)
    Mc = shipmat('or_canvas', C['canvas'], rough=0.9, spec=0.0, blot=0.12)
    Ms = shipmat('or_streak', C['streak'], rough=0.8, spec=0.05, blot=0.2)
    Mr = shipmat('or_rust', C['rust'], rough=0.9, spec=0.0, blot=0.25)
    Mgl = shipmat('or_gilt', C['gilt'], rough=0.35, spec=0.6, blot=0.05)
    Mp = shipmat('or_port', C['port'], rough=0.2, spec=0.6, blot=0.0)
    Mro = shipmat('or_rope', C['rope'], rough=0.9, spec=0.0, blot=0.0)
    root = link(bpy.data.objects.new(name, None))
    L, B, D, KEEL = 107.0, 21.0, 3.6, -7.3
    X = lambda u: (u - 0.5) * L
    r_ = random.Random(zlib.crc32(name.encode()))

    def hb(u):
        if u > 0.60:
            s = 1.0 - ((u - 0.60) / 0.40) ** 2.1
        elif u < 0.22:
            s = 0.50 + 0.50 * math.sin(u / 0.22 * math.pi / 2) ** 0.8
        else:
            s = 1.0
        return max(0.015, s) * B / 2

    def dz(u):
        return D + 0.55 * max(0.0, (u - 0.8) / 0.2) ** 2

    H = SB()
    NS = 54
    rings = []
    for k in range(NS + 1):
        u = k / NS
        b, z = hb(u), dz(u)
        bw = max(0.3, b) if u > 0.9 else b                        # the ram: the underwater body stays full to the stem
        e = max(0.0, (u - 0.90) / 0.10) ** 1.6
        s = max(0.0, (0.06 - u) / 0.06) ** 1.5                    # the stern: a short counter over the rudder
        xk, xw, xd = X(u) + 3.4 * e + 2.2 * s, X(u) + 2.3 * e + 1.2 * s, X(u) - 1.4 * s
        rings.append([(xk, 0.0, KEEL + 0.6 * e), (xk, bw * 0.72, KEEL + 0.7), (xw, bw * 0.98, -2.6), (xw, max(b, bw * 0.8), 0.35),
                      (xd, b, z - 0.45), (xd, b * 0.985, z)])
    mats = [Mb, Mb, Mb, Mh, Mh]
    for sgn in (1, -1):
        for k in range(NS):
            a, b = rings[k], rings[k + 1]
            for j in range(5):
                q = [a[j], a[j + 1], b[j + 1], b[j]]
                q = [(p[0], sgn * p[1], p[2]) for p in q]
                H.poly(q if sgn < 0 else q[::-1], [(0, 1, 2, 3)], mats[j])
    for k in range(NS):                                           # the weather deck
        a, b = rings[k], rings[k + 1]
        H.poly([(a[5][0], -a[5][1], a[5][2]), (b[5][0], -b[5][1], b[5][2]), (b[5][0], b[5][1], b[5][2]), (a[5][0], a[5][1], a[5][2])],
               [(0, 1, 2, 3)], Md)
    for rg in (rings[0], rings[NS]):                              # close the ends
        H.poly([(p[0], p[1], p[2]) for p in rg] + [(p[0], -p[1], p[2]) for p in rg[::-1]], [tuple(range(12))], Mh)
    # the waterway and sheer strake: a darker line under the deck edge; portholes; coal and rust streaks; coaling ports
    for k in range(NS):
        ua, ub = k / NS, (k + 1) / NS
        if not 0.03 < ua < 0.96:
            continue
        for sgn in (-1, 1):
            ya, yb = sgn * (hb(ua) + 0.012), sgn * (hb(ub) + 0.012)
            H.poly([(X(ua), ya, dz(ua) - 0.5), (X(ub), yb, dz(ub) - 0.5), (X(ub), yb, dz(ub) - 0.42), (X(ua), ya, dz(ua) - 0.42)],
                   [(0, 1, 2, 3)], Ms)
    x = X(0.07)
    while x < X(0.9):
        u = x / L + 0.5
        for sgn in (-1, 1):
            y = sgn * (hb(u) + 0.02)
            H.box(x - 0.17, y - 0.02, dz(u) - 1.5, x + 0.17, y + 0.02, dz(u) - 1.16, Mp)
            if r_.random() < 0.45:
                ln = r_.uniform(0.5, 1.9)
                H.box(x - 0.07, y - 0.012, dz(u) - 1.5 - ln, x + 0.07, y + 0.012, dz(u) - 1.5, Mr if r_.random() < 0.35 else Ms)
        x += 2.55
    for cx in (-13.0, -6.0, 1.0, 8.0):                            # coaling ports amidships, a broad coal-dust fan below each
        for sgn in (-1, 1):
            u = cx / L + 0.5
            y = sgn * (hb(u) + 0.02)
            H.box(cx - 0.45, y - 0.03, 1.5, cx + 0.45, y + 0.03, 2.3, Mk)
            H.poly([(cx - 0.45, y + 0.012 * sgn, 1.5), (cx + 0.45, y + 0.012 * sgn, 1.5), (cx + 0.75, y + 0.012 * sgn, 0.3), (cx - 0.7, y + 0.012 * sgn, 0.3)],
                   [(0, 1, 2, 3)], Ms)
    for sgn in (-1, 1):                                           # hawse pipes with rust weeps, the anchors on their beds
        u = 0.92
        y = sgn * (hb(u) + 0.04)
        H.box(X(u) - 0.4, y - 0.04, dz(u) - 1.5, X(u) + 0.4, y + 0.04, dz(u) - 0.85, Mk)
        H.box(X(u) - 0.12, y - 0.015, 0.4, X(u) + 0.12, y + 0.015, dz(u) - 1.5, Mr)
        u = 0.885
        y = sgn * (hb(u) + 0.1)
        H.box(X(u) - 1.3, y - 0.08, dz(u) - 1.0, X(u) + 1.3, y + 0.08, dz(u) - 0.75, Mk)
        H.box(X(u) - 0.15, y - 0.08, dz(u) - 1.9, X(u) + 0.15, y + 0.08, dz(u) - 0.75, Mk)
        H.box(X(u) - 0.75, y - 0.1, dz(u) - 2.1, X(u) + 0.75, y + 0.1, dz(u) - 1.8, Mk)
    # the gilt scroll on the stem
    for sgn in (-1, 1):
        H.poly([(X(1) - 0.2, sgn * 0.2, D - 0.4), (X(1) - 3.6, sgn * 1.25, D - 0.7), (X(1) - 3.2, sgn * 1.2, D - 1.7), (X(1) + 0.9, sgn * 0.25, D - 1.5)],
               [(0, 1, 2, 3)], Mgl)
    hull = H.build(name + '_hull', root)

    U = SB()
    # ---- the central citadel (casemate deck, hull colour) and the buff house on it
    c0, c1, ctop = -18.5, 18.5, D + 2.5

    def plan(x0, x1, hw, ch):
        return [(x0, -hw + ch), (x0 + ch, -hw), (x1 - ch, -hw), (x1, -hw + ch), (x1, hw - ch), (x1 - ch, hw), (x0 + ch, hw), (x0, hw - ch)]

    def prism(pl, z0, z1, m, top=None):
        n = len(pl)
        vs = [(x, y, z0) for x, y in pl] + [(x, y, z1) for x, y in pl]
        U.poly(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
        U.poly([(x, y, z1) for x, y in pl], [tuple(range(n))], top or m)
    prism(plan(c0, c1, B / 2 - 0.25, 4.0), D, ctop, Mh, Md)
    for x in range(int(c0) + 5, int(c1) - 4, 3):                 # doors, scuttles and the 6-inch casemates along the citadel
        for sgn in (-1, 1):
            U.box(x, sgn * (B / 2 - 0.25) - 0.03, D + 1.25, x + 0.42, sgn * (B / 2 - 0.25) + 0.03, D + 1.67, Mp)
    for cx in (-3.0, 3.0):
        for sgn in (-1, 1):
            y = sgn * (B / 2 - 0.2)
            U.box(cx - 1.1, y - 0.05, D + 0.5, cx + 1.1, y + 0.05, D + 1.9, Mk)
            U.cyl((cx, y, D + 1.2), (cx + 0.6 * (1 if cx > 0 else -1), y + sgn * 3.4, D + 1.25), 0.2, 0.16, Mg, n=8)
    htop = ctop + 2.4
    prism(plan(-13.0, 14.0, 5.2, 1.2), ctop, htop, Mu, Md)
    for x in range(-12, 13, 3):
        for sgn in (-1, 1):
            U.box(x, sgn * 5.2 - 0.03, ctop + 0.5, x + 0.7, sgn * 5.2 + 0.03, ctop + 1.9, Mk if x % 6 == 0 else Mp)
    # ---- the big 13-inch turrets fore and aft: a low barbette ring, a round flat-topped house, sighting hoods, two guns
    for tx, sg in ((30.0, 1), (-30.0, -1)):
        u = tx / L + 0.5
        z0 = dz(u)
        U.ocyl(tx, 0, z0 - 0.05, z0 + 0.55, 5.1, 5.1, Mh, n=24)
        U.ocyl(tx, 0, z0 + 0.55, z0 + 2.75, 4.6, 4.6, Mt, n=24, taper=0.96)
        U.ocyl(tx, 0, z0 + 2.75, z0 + 2.95, 4.2, 4.2, Mt, n=24, taper=0.6)
        for hy in (-2.3, 0.0, 2.3):
            U.box(tx + sg * 0.4 - 0.45, hy - 0.4, z0 + 2.9, tx + sg * 0.4 + 0.45, hy + 0.4, z0 + 3.4, Mt)
            U.box(tx + sg * 0.86 - 0.02 * sg, hy - 0.25, z0 + 3.1, tx + sg * 0.88, hy + 0.25, z0 + 3.25, Mp)
        for gy in (-1.3, 1.3):
            U.box(tx + sg * 3.9, gy - 0.8, z0 + 0.9, tx + sg * 4.75, gy + 0.8, z0 + 2.3, Mk)
            U.cyl((tx + sg * 4.0, gy, z0 + 1.6), (tx + sg * 9.0, gy, z0 + 1.75), 0.62, 0.52, Mg, n=12)
            U.cyl((tx + sg * 9.0, gy, z0 + 1.75), (tx + sg * 14.6, gy, z0 + 1.9), 0.52, 0.40, Mg, n=12)
            U.cyl((tx + sg * 14.55, gy, z0 + 1.9), (tx + sg * 14.7, gy, z0 + 1.905), 0.3, 0.3, Mk, n=10)
    # ---- the four 8-inch turrets high on tall barbettes at the corners of the house
    for tx, sg in ((15.0, 1), (-14.0, -1)):
        for ty in (-7.3, 7.3):
            U.ocyl(tx, ty, D, htop + 0.5, 2.55, 2.55, Mh, n=16)
            U.ocyl(tx, ty, htop + 0.5, htop + 2.2, 2.8, 2.8, Mt, n=16, taper=0.93)
            U.ocyl(tx, ty, htop + 2.2, htop + 2.35, 2.5, 2.5, Mt, n=16, taper=0.5)
            for gy in (-0.7, 0.7):
                U.box(tx + sg * 2.3, ty + gy - 0.4, htop + 0.9, tx + sg * 2.85, ty + gy + 0.4, htop + 1.8, Mk)
                U.cyl((tx + sg * 2.4, ty + gy, htop + 1.35), (tx + sg * 9.4, ty + gy, htop + 1.5), 0.3, 0.22, Mg, n=8)
    # ---- funnels: two, close together, buff with soot-black tops; steam pipes; casings
    FUN = (4.5, -5.0)
    ftop = htop + 14.5
    for fx in FUN:
        U.ocyl(fx, 0, htop - 0.1, htop + 1.6, 2.6, 2.4, Mu, n=16)
        U.ocyl(fx, 0, htop + 1.6, ftop - 2.2, 1.85, 1.85, Mf, n=18)
        U.ocyl(fx, 0, ftop - 2.2, ftop, 1.9, 1.9, Mft, n=18)
        U.ocyl(fx, 0, ftop - 0.3, ftop + 0.02, 1.6, 1.6, Mk, n=18)
        for zz in (htop + 5.0, htop + 9.0):
            U.ocyl(fx, 0, zz, zz + 0.12, 1.9, 1.9, Mm, n=18, caps=False)
        U.cyl((fx - 2.15, 0, htop + 1.6), (fx - 2.15, 0, ftop - 1.0), 0.16, 0.16, Mf, n=6)
        for a in (0.9, 2.3, 4.0, 5.4):                            # funnel guys
            U.cyl((fx + 1.8 * math.cos(a), 1.8 * math.sin(a), ftop - 3.0), (fx + 5.5 * math.cos(a), 5.0 * math.sin(a), htop), 0.03, 0.03, Mro, n=3, caps=False)
    # ---- ventilator cowls round the funnels (mouths to the bow)
    for vx, vy, vh in ((8.4, 3.1, 4.6), (8.4, -3.1, 4.6), (0.0, 3.6, 5.2), (0.0, -3.6, 5.2), (-9.4, 3.1, 4.2), (-9.4, -3.1, 4.2), (-1.5, 0.0, 6.0)):
        U.cyl((vx, vy, htop), (vx, vy, htop + vh), 0.42, 0.42, Mu, n=10)
        p0 = Vector((vx, vy, htop + vh - 0.1))
        d_ = Vector((1.0, 0.0, 0.55)).normalized()
        U.cyl(p0, p0 + d_ * 1.0, 0.46, 0.85, Mu, n=10, caps=False)
        U.cyl(p0 + d_ * 0.97, p0 + d_ * 1.0, 0.8, 0.8, Mk, n=10)
    # ---- the military mast, forward: a stout tube, two fighting tops (round tubs), a pole topmast, a yard, a gaff
    MX = 12.5
    U.cyl((MX, 0, htop), (MX, 0, 30.0), 0.85, 0.6, Mm, n=14)
    TOPS = []
    for tz, tr in ((17.0, 1.85), (24.2, 1.5)):
        U.cyl((MX, 0, tz - 0.9), (MX, 0, tz), 0.9, tr, Mm, n=18)                     # the flared support
        U.cyl((MX, 0, tz), (MX, 0, tz + 0.06), tr, tr, Md, n=18)                      # the floor
        U.cyl((MX, 0, tz), (MX, 0, tz + 1.05), tr, tr + 0.04, Mm, n=18, caps=False)  # the tub wall (two-sided)
        U.cyl((MX, 0, tz + 1.05), (MX, 0, tz + 1.12), tr + 0.07, tr + 0.07, Mk, n=18, caps=False)
        for a in range(3):                                                        # the light guns on the rim
            ang = a * 2 * math.pi / 3 + 0.6
            U.cyl((MX + (tr - 0.1) * math.cos(ang), (tr - 0.1) * math.sin(ang), tz + 1.25),
                  (MX + (tr + 0.9) * math.cos(ang), (tr + 0.9) * math.sin(ang), tz + 1.3), 0.06, 0.05, Mg, n=5)
        TOPS.append((MX, 0.0, tz + 0.06, tr))
    U.cyl((MX, 0, 29.5), (MX, 0, 41.0), 0.24, 0.1, Mm, n=8)
    U.cyl((MX, -4.6, 33.0), (MX, 4.6, 33.0), 0.1, 0.08, Mm, n=5)
    U.cyl((MX - 0.3, 0, 27.5), (MX - 6.5, 0, 30.2), 0.08, 0.07, Mm, n=5)
    # ---- the bridge round the mast foot: pilot house, the wings with canvas dodgers, the conning tower ahead of it
    U.ocyl(19.8, 0, ctop, htop + 0.9, 1.6, 1.6, Mh, n=14)
    U.box(19.75, -1.3, htop + 0.35, 21.45, 1.3, htop + 0.55, Mp)
    U.box(14.2, -2.2, htop, 17.6, 2.2, htop + 2.3, Mu)
    U.box(14.15, -2.24, htop + 1.25, 17.66, 2.24, htop + 1.85, Mp)
    WZ = htop + 2.3
    U.box(13.2, -8.2, WZ, 18.4, 8.2, WZ + 0.14, Md)
    U.box(18.3, -8.2, WZ + 0.14, 18.4, 8.2, WZ + 1.15, Mc)                           # canvas dodgers, lashed
    for sgn in (-1, 1):
        U.box(13.2, sgn * 8.2 - 0.05, WZ + 0.14, 18.4, sgn * 8.2 + 0.05, WZ + 1.15, Mc)
        U.cyl((16.0, sgn * 7.3, WZ + 0.14), (16.0, sgn * 7.3, WZ + 1.5), 0.12, 0.12, Mk, n=6)       # searchlights
        U.cyl((15.8, sgn * 7.3, WZ + 1.75), (16.5, sgn * 7.3, WZ + 1.75), 0.38, 0.38, Mk, n=10)
        for sx in (13.4, 18.2):
            U.cyl((sx, sgn * 7.9, htop), (sx, sgn * 7.9, WZ), 0.07, 0.07, Mk, n=4)
    U.box(14.6, -1.6, WZ + 0.14, 16.8, 1.6, WZ + 2.2, Mu)                           # the chart house on the bridge
    U.box(14.55, -1.64, WZ + 1.3, 16.86, 1.64, WZ + 1.8, Mp)
    # ---- the after bridge
    U.box(-12.5, -4.2, htop, -9.5, 4.2, htop + 0.14, Md)
    # ---- boat cranes amidships (goosenecks), boats griped in on skids and covered
    for sgn in (-1, 1):
        pts = [Vector((-0.4, sgn * 5.9, ctop)), Vector((-0.4, sgn * 5.9, 15.2))]
        for i in range(1, 8):
            a = i / 7 * math.pi * 0.62
            pts.append(Vector((-0.4, sgn * (5.9 + 5.2 * math.sin(a)), 15.2 + 4.2 * (1 - math.cos(a)) * 0.55 + 2.0 * math.sin(a))))
        U.tube(pts, 0.34, Mu, n=8)
        U.cyl(pts[-1], pts[-1] - Vector((0, 0, 3.0)), 0.04, 0.04, Mro, n=3)
        U.box(-0.7, sgn * 5.9 - 0.5, ctop, -0.1, sgn * 5.9 + 0.5, ctop + 1.2, Mk)
    for bx, by, bl in ((-9.5, 2.6, 9.0), (-9.5, -2.6, 9.0), (9.6, 3.3, 7.6), (9.6, -3.3, 7.6), (-2.0, 7.0, 8.4), (-2.0, -7.0, 8.4)):
        z = (htop if abs(by) < 5 else ctop) + 0.95
        bw = 1.15
        vs = [(bx - bl / 2, by, z), (bx - bl / 2 + 1.0, by - bw, z), (bx + bl / 2 - 1.7, by - bw, z), (bx + bl / 2, by, z),
              (bx + bl / 2 - 1.7, by + bw, z), (bx - bl / 2 + 1.0, by + bw, z)]
        bt = [(v[0] * 0.9 + bx * 0.1, by + (v[1] - by) * 0.55, z - 0.85) for v in vs]
        U.poly(vs + bt, [(6, 11, 10, 9, 8, 7)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], Mbo)
        U.poly([(v[0], v[1], v[2] + (0.28 if abs(v[1] - by) < 0.1 else 0.0)) for v in vs] + [(bx, by, z + 0.42)],
               [(i, (i + 1) % 6, 6) for i in range(6)], Mc)
        for ex in (bx - bl / 2 + 1.3, bx + bl / 2 - 2.0):
            U.box(ex - 0.08, by - bw, z - 0.95, ex + 0.08, by + bw, z - 0.6, Mk)
    # ---- the forecastle and quarterdeck: capstan, bitts, hatches, cable, ventilators, the breakwater strip
    U.ocyl(44.5, 0, dz(0.915), dz(0.915) + 0.9, 0.6, 0.6, Mk, n=10)
    U.ocyl(44.5, 0, dz(0.915) + 0.9, dz(0.915) + 1.05, 0.8, 0.8, Mk, n=10)
    for sgn in (-1, 1):
        U.box(47.0, sgn * 1.1 - 0.09, dz(0.94), 49.4, sgn * 1.1 + 0.09, dz(0.94) + 0.1, Mk)          # the cables
        for bx in (41.0, 47.8):
            for o in (-0.35, 0.35):
                U.ocyl(bx + o, sgn * 2.6, dz(0.9), dz(0.9) + 0.55, 0.17, 0.17, Mk, n=8)
    U.box(37.3, -1.2, dz(0.85), 39.3, 1.2, dz(0.85) + 0.45, Mh)
    U.box(37.2, -1.3, dz(0.85) + 0.45, 39.4, 1.3, dz(0.85) + 0.55, Mk)
    U.box(-40.0, -1.4, D, -37.5, 1.4, D + 0.5, Mh)
    U.box(-44.5, -1.0, D, -42.5, 1.0, D + 0.75, Mu)
    for vx, vy in ((23.0, 4.5), (23.0, -4.5), (-23.5, 4.5), (-23.5, -4.5)):
        U.cyl((vx, vy, D), (vx, vy, D + 1.5), 0.25, 0.25, Mh, n=8)
        U.cyl((vx, vy, D + 1.5), (vx, vy, D + 1.65), 0.5, 0.5, Mh, n=8)
    # ---- rails: stanchions and two wires round the low decks; jackstaff and ensign staff
    for sgn in (-1, 1):
        prev = None
        for k in range(NS * 2 + 1):
            u = k / (NS * 2)
            if not (0.02 < u < 0.985) or abs(X(u)) < 19.5:
                prev = None
                continue
            p = Vector((X(u), sgn * hb(u) * 0.975, dz(u)))
            U.box(p.x - 0.025, p.y - 0.025, p.z, p.x + 0.025, p.y + 0.025, p.z + 1.0, Mk)
            if prev is not None:
                for hz in (0.5, 1.0):
                    U.cyl(prev + Vector((0, 0, hz)), p + Vector((0, 0, hz)), 0.014, 0.014, Mk, n=3, caps=False)
            prev = p
    U.cyl((X(1) - 1.2, 0, dz(1)), (X(1) - 1.2, 0, dz(1) + 3.4), 0.05, 0.04, Mm, n=5)
    STAFF = (X(0) + 0.3, 0.0, D)
    U.cyl(STAFF, (STAFF[0] - 0.9, 0, D + 6.2), 0.07, 0.05, Mm, n=5)
    up = U.build(name + '_upper', root)
    # ---- rigging: shrouds from the lower top, stays, signal halyards
    Rg = SB()
    for sgn in (-1, 1):
        for dx_ in (-1.8, -0.4, 1.0):
            Rg.cyl((MX + dx_ * 0.3, sgn * 1.7, 16.9), (MX + dx_, sgn * 5.15, htop + 0.1), 0.035, 0.035, Mro, n=3, caps=False)
        Rg.cyl((MX, sgn * 4.4, 33.0), (16.4, sgn * 6.2, WZ + 1.2), 0.016, 0.016, Mro, n=3, caps=False)
        Rg.cyl((MX, sgn * 1.4, 24.2), (MX - 1.0, sgn * 5.0, htop + 0.1), 0.028, 0.028, Mro, n=3, caps=False)
    Rg.cyl((MX, 0, 29.6), (X(1) - 1.3, 0, dz(1) + 0.4), 0.03, 0.03, Mro, n=3, caps=False)
    Rg.cyl((MX, 0, 38.0), (FUN[1] - 6.0, 0, htop + 0.3), 0.025, 0.025, Mro, n=3, caps=False)
    rig = Rg.build(name + '_rig', root)
    info = dict(root=root, X=X, hb=hb, dz=dz, D=D, L=L, B=B, htop=htop, ctop=ctop, wingz=WZ, mast_x=MX, tops=TOPS, funnels=FUN,
                ftop=ftop, staff=(STAFF[0] - 0.9, 0.0, D + 6.2), bow=(X(1), 0.0, dz(1)), parts=[hull, up, rig], turret_x=30.0,
                rope=Mro, mats=dict(hull=Mh, mast=Mm, dark=Mk, deck=Md))
    if flag:
        # the 45-star ensign: read only as stripes and a blue canton; a rigid, rippling sheet streaming aft (deformed
        # per frame by flag_update)
        nx, ny, FW, FH = 14, 7, 3.9, 2.05
        vs = [(0.0, 0.0, 0.0)] * ((nx + 1) * (ny + 1))
        fs = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
        me = bpy.data.meshes.new(name + '_ensign')
        me.from_pydata(vs, [], fs)
        ul = me.uv_layers.new()
        for l in me.loops:
            i, j = divmod(l.vertex_index, ny + 1)
            ul.data[l.index].uv = (i / nx, j / ny)
        fp = os.path.join(ROOT, 'ep3', 'blender', 'assets', 'us_flag_45.png')
        me.materials.append(img_mat(name + '_flagm', fp, rough=0.9, translucent=0.3) if os.path.exists(fp) else emat('flag', '#a03028', 0.2))
        fl = link(bpy.data.objects.new(name + '_ensign', me))
        fl.parent = root
        fl.location = info['staff']

        def flag_update(f, _me=me):
            t = f / FPS
            co = []
            for i in range(nx + 1):
                u = i / nx
                for j in range(ny + 1):
                    v = j / ny
                    rip = 0.16 * u * math.sin(9.0 * u - 14.0 * t + 1.5 * v) + 0.07 * u * math.sin(23.0 * u - 31.0 * t)
                    co += [-u * FW * (1 - 0.03 * abs(rip)), rip, -FH + v * FH - 0.25 * u * u + 0.05 * u * math.sin(17 * u - 22 * t)]
            _me.vertices.foreach_set('co', co)
            _me.update()
        flag_update(0)
        info['flag_update'] = flag_update
    return root, info
