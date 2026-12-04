# Ep 3 cold open: the Bells of Balangiga. One parametric Spanish colonial bell, revolved from a real bell section
# (crown, rounded shoulder, long slightly flared waist, thick sound bow, flared lip, real wall thickness), with six cast
# canons round a central loop, raised rings (three at the shoulder, two above the sound bow, one at the lip), a band of
# illegible raised "lettering", the Franciscan emblem in relief on the waist (a Latin cross with two crossed forearms in
# front, one bare and one sleeved, hands open), a plain cross on the back, and an iron clapper on a strap with a ball and
# flight. Bronze: warm brown patina, verdigris in the recesses (cavity + AO), worn bright edges, cast pitting.
#
# Three bells from one module (FACTS_bells_kawit.md B2):
#   b1853  ~0.76 m tall, 0.79 m mouth (the oldest, 1853 or 1863)
#   b1889  ~0.70 m tall, 0.71 m mouth (1889)
#   b1895  ~0.58 m tall, 0.51 m mouth (1895): the smallest, rung in 2018, the hero of the close-ups
#
# As a library (balangiga.py): B = {'__name__': 'bell'}; exec(open(bell.py).read(), B); B['build_bell']('b1895', ...)
# On its own, the studio stills for approval (EEVEE legacy, Blender 4.1):
#   blender -b --python render/utf8.py --python ep3/blender/bell.py -- <out_dir> [scale%]
#   BELLMODE  all (default) | turn (hero turntable, 8 angles) | trio (the three side by side) | detail (emblem, crown, mouth)
#             | swing (a 3 s, 12 fps swing test of the hero: the clapper lag; strike frames logged)
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

SPECS = {
    # total height incl. crown (m), mouth diameter (m), crown share of the height, waist fullness, seed, verdigris, wear
    'b1853': dict(total=0.76, mouth=0.79, crown=0.16, waist=1.03, seed=53, verd=0.95, wear=0.55, back='cross'),
    'b1889': dict(total=0.70, mouth=0.71, crown=0.16, waist=1.0, seed=89, verd=0.8, wear=0.6, back='cross'),
    'b1895': dict(total=0.58, mouth=0.508, crown=0.17, waist=0.98, seed=95, verd=0.7, wear=0.8, back='cross'),
}
HERO = 'b1895'

# the section, normalised: r as a fraction of the mouth radius, z as a fraction of the body height (lip 0, head 1)
OUTER = [(1.000, 0.000), (0.998, 0.020), (0.982, 0.048), (0.952, 0.088), (0.902, 0.142), (0.834, 0.212), (0.770, 0.292),
         (0.716, 0.390), (0.682, 0.500), (0.657, 0.620), (0.642, 0.740), (0.632, 0.840), (0.616, 0.905), (0.580, 0.952),
         (0.505, 0.986), (0.420, 1.000), (0.200, 1.000), (0.0005, 1.000)]
INNER = [(0.0005, 0.958), (0.200, 0.957), (0.360, 0.952), (0.470, 0.932), (0.530, 0.898), (0.555, 0.840), (0.567, 0.740),
         (0.580, 0.620), (0.600, 0.500), (0.630, 0.400), (0.675, 0.300), (0.730, 0.220), (0.780, 0.150), (0.815, 0.092),
         (0.846, 0.042), (0.872, 0.004)]
LIP = [(0.890, -0.004), (0.975, -0.004)]                       # the flat of the lip between the inner and outer edges
RINGS = [(0.060, 0.010), (0.205, 0.009), (0.243, 0.009), (0.775, 0.009), (0.868, 0.008), (0.893, 0.008)]   # (z, half width)
RING_A = 0.020                                                 # how proud a ring stands (fraction of the mouth radius)
BAND = (0.790, 0.853)                                          # the lettering band between the shoulder rings
EMB_Z, EMB_H = 0.50, 0.37                                      # the emblem's centre and height (fractions of the body height)

BRONZE_A, BRONZE_B, PATINA = '#6f5a36', '#5a462a', '#3e301d'
VERD_A, VERD_B, BRIGHT, IRON, IRON_LT = '#4d695c', '#6c8a7c', '#a8864f', '#2e2925', '#4a4038'


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def _link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


# ---------------------------------------------------------------- the section
def catmull(pts, step):
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = (Vector(pts[max(i - 1, 0)]), Vector(pts[i]), Vector(pts[i + 1]), Vector(pts[min(i + 2, n - 1)]))
        k = max(2, int(math.ceil((p2 - p1).length / step)))
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(Vector(pts[-1]))
    return out


def ring_bump(zn, R):
    d = 0.0
    for z0, w in RINGS:
        u = (zn - z0) / w
        if abs(u) < 1.0:
            d = max(d, math.sqrt(1.0 - u * u) ** 0.8)
    return d * RING_A * R


def section(sp):
    """the closed section in metres: inner roof centre -> inner wall -> lip -> outer wall -> head centre; plus r_out(z)"""
    R = sp['mouth'] / 2
    h = sp['total'] * (1 - sp['crown'])
    wf = sp['waist']

    def sc_(pts):
        res = []
        for r, z in pts:
            f = 1.0 + (wf - 1.0) * math.sin(math.pi * min(1.0, max(0.0, (z - 0.15) / 0.8)))     # fullness of the waist
            res.append((r * R * f, z * h))
        return res
    step = max(0.0012, R * 0.0055)
    inner = catmull(sc_(INNER), step * 1.6)
    outer = catmull(sc_([INNER[-1]] + LIP + OUTER), step)[1:]
    base = [(p.x, p.y) for p in outer]
    pts = [(p.x, p.y, False) for p in inner[:-1]]
    for p in outer:
        zn = p.y / h
        pts.append((p.x + ring_bump(zn, R), p.y, True))
    zs = [(z, r) for r, z in base if 0.12 * h < z < 0.98 * h]
    zs.sort()

    def r_out(z):
        lo, hi = 0, len(zs) - 1
        if z <= zs[0][0]:
            return zs[0][1]
        if z >= zs[-1][0]:
            return zs[-1][1]
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if zs[mid][0] < z:
                lo = mid
            else:
                hi = mid
        (z0, r0), (z1, r1) = zs[lo], zs[hi]
        return r0 + (r1 - r0) * (z - z0) / max(1e-9, z1 - z0)
    return pts, r_out, R, h


def revolve(name, pts, nseg):
    bm = bmesh.new()
    rings = []
    for r, z, _ in pts:
        if r < 0.002:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.sin(2 * math.pi * k / nseg), -r * math.cos(2 * math.pi * k / nseg), z)) for k in range(nseg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(nseg):
            k1 = (k + 1) % nseg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[k1], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k1], b[0]))
            else:
                bm.faces.new((a[k], a[k1], b[k1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------- relief on the waist: strokes in (u along the surface, v up, w out)
class Relief:
    def __init__(s):
        s.v, s.f = [], []

    def stroke(s, pts, widths, depth, step=0.004, crown=0.3, base=-0.003, taper_end=None):
        """a raised stroke along a centreline (u, v) with a width per control point; a rounded (pentagon) section"""
        P = [Vector(p) for p in pts]
        W = list(widths) if isinstance(widths, (list, tuple)) else [widths] * len(P)
        cum = [0.0]
        for a, b in zip(P, P[1:]):
            cum.append(cum[-1] + (b - a).length)
        tot = cum[-1]
        if tot < 1e-6:
            return
        n = max(2, int(math.ceil(tot / step)) + 1)
        samp = []
        for i in range(n):
            t = tot * i / (n - 1)
            j = 0
            while j < len(cum) - 2 and cum[j + 1] < t:
                j += 1
            u = (t - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
            c = P[j].lerp(P[j + 1], u)
            w = W[j] + (W[j + 1] - W[j]) * u
            d = (P[j + 1] - P[j]).normalized()
            samp.append((c, w, d))
        a0 = len(s.v)
        sh = depth * (1 - crown)
        for c, w, d in samp:
            nrm = Vector((-d.y, d.x))
            L, Rr = c + nrm * w / 2, c - nrm * w / 2
            s.v += [(L.x, L.y, base), (L.x, L.y, sh), (c.x, c.y, depth), (Rr.x, Rr.y, sh), (Rr.x, Rr.y, base)]
        for i in range(n - 1):
            a, b = a0 + i * 5, a0 + (i + 1) * 5
            for k in range(4):
                s.f.append((a + k, a + k + 1, b + k + 1, b + k))
            s.f.append((a + 4, a, b, b + 4))                  # the bottom (buried in the bell)
        s.f.append(tuple(a0 + k for k in range(5))[::-1])
        e = a0 + (n - 1) * 5
        s.f.append(tuple(e + k for k in range(5)))

    def build(s, name, mapper, m):
        bm = bmesh.new()
        vs = [bm.verts.new(mapper(*p)) for p in s.v]
        for f in s.f:
            try:
                bm.faces.new([vs[i] for i in f])
            except ValueError:
                pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = _link(bpy.data.objects.new(name, me))
        me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        return ob


def emblem(rel, E, sleeve_side=1):
    """the Franciscan emblem, units of the emblem height E, centred on (0, 0): the cross behind, the arms in front"""
    def S(pts, w, d, **kw):
        rel.stroke([(x * E, y * E) for x, y in pts], [v * E for v in w] if isinstance(w, (list, tuple)) else w * E, d * E, **kw)
    # the Latin cross on a stepped base, the ends a little flared
    S([(0.0, -0.47), (0.0, -0.40), (0.0, 0.40), (0.0, 0.50)], [0.125, 0.10, 0.10, 0.125], 0.034)
    S([(-0.33, 0.24), (-0.27, 0.24), (0.27, 0.24), (0.33, 0.24)], [0.125, 0.10, 0.10, 0.125], 0.034)
    S([(-0.13, -0.505), (0.13, -0.505)], 0.06, 0.034)
    S([(-0.20, -0.565), (0.20, -0.565)], 0.06, 0.034)

    def hand(wrist, ang, mirror):
        """an open hand, raised: the palm and four fingers fanning up, the thumb toward the cross"""
        ca, sa = math.cos(ang), math.sin(ang)

        def rot(x, y):
            x = x * mirror
            return (wrist[0] + x * ca - y * sa, wrist[1] + x * sa + y * ca)
        S([rot(0.0, 0.0), rot(0.0, 0.085)], [0.09, 0.118], 0.064)                 # palm
        for k, (x0, L, a) in enumerate(((-0.036, 0.075, 0.18), (-0.012, 0.088, 0.06), (0.013, 0.084, -0.05), (0.035, 0.066, -0.17))):
            x1, y1 = x0 + math.sin(-a) * L, 0.085 + math.cos(a) * L
            S([rot(x0 * 1.1, 0.08), rot(x1 * 1.1, y1)], [0.031, 0.024], 0.06, step=0.003)
        S([rot(0.045, 0.02), rot(0.085, 0.07)], [0.028, 0.02], 0.058, step=0.003)     # thumb
    # the arms cross in front of the upright, below the crossbar; each hand opens beside the upright
    s_ = sleeve_side
    # the sleeved forearm (St Francis): a habit sleeve flaring from the elbow to a wide opening with a hem, the forearm out of it
    d = Vector((-0.38 * s_, 0.29)).normalized()
    nv = Vector((-d.y, d.x))
    S([(0.47 * s_, -0.44), (0.30 * s_, -0.31), (0.13 * s_, -0.17)], [0.13, 0.175, 0.25], 0.066)
    o = Vector((0.13 * s_, -0.17))
    S([tuple(o + nv * 0.135), tuple(o - nv * 0.135)], 0.05, 0.076, step=0.003)        # the hem of the opening
    for off, k0, k1 in ((0.035, 0.15, 0.8), (-0.045, 0.3, 0.85)):                    # drape lines along the sleeve
        a_, b_ = Vector((0.47 * s_, -0.44)), o
        p0, p1 = a_.lerp(b_, k0) + nv * off * (0.6 + k0), a_.lerp(b_, k1) + nv * off * (0.6 + k1) * 1.6
        S([tuple(p0), tuple(p1)], 0.014, 0.074, step=0.003)
    S([tuple(o - d * 0.02), (-0.20 * s_, 0.09)], [0.095, 0.07], 0.06)             # the forearm, out of the sleeve
    hand((-0.20 * s_, 0.09), math.radians(28) * s_, -s_)
    # the bare forearm (Christ), over the sleeve: elbow at the other edge, a swell of muscle, across to the hand by the upright
    S([(-0.44 * s_, -0.42), (-0.30 * s_, -0.30), (0.0, -0.065), (0.20 * s_, 0.08)], [0.10, 0.125, 0.09, 0.07], 0.088)
    hand((0.20 * s_, 0.08), -math.radians(28) * s_, s_)


def plain_cross(rel, E):
    def S(pts, w, d):
        rel.stroke([(x * E, y * E) for x, y in pts], w * E, d * E)
    S([(0.0, -0.42), (0.0, 0.42)], 0.09, 0.035)
    S([(-0.24, 0.20), (0.24, 0.20)], 0.09, 0.035)


def lettering(rel, circ, Hb, seed):
    """an illegible inscription: glyph-like clusters of short raised strokes round the whole band, with word gaps"""
    rr = random.Random(seed)
    gw = Hb * 0.62
    u = rr.uniform(0, gw)
    while u < circ - gw:
        if rr.random() < 0.13:
            u += gw * 1.4                                      # a word gap
            continue
        k = rr.choice((1, 2, 2, 3))
        x0 = u
        for j in range(k):
            kind = rr.random()
            y0, y1 = -Hb * 0.5, Hb * 0.5
            if kind < 0.45:
                rel.stroke([(x0 + rr.uniform(0, gw * 0.5), y0), (x0 + rr.uniform(0, gw * 0.5), y1)], Hb * 0.13, Hb * 0.11, step=Hb)
            elif kind < 0.75:
                y = rr.choice((y0 + Hb * 0.08, 0.0, y1 - Hb * 0.08))
                rel.stroke([(x0, y), (x0 + gw * 0.6, y)], Hb * 0.12, Hb * 0.10, step=Hb)
            else:
                rel.stroke([(x0, y0), (x0 + gw * 0.55, y1)], Hb * 0.12, Hb * 0.10, step=Hb)
        u += gw * rr.uniform(0.85, 1.15)


# ---------------------------------------------------------------- tubes (canons, staples)
def sweep(bm, path, r, n, pnorm):
    """a tube of n sides along a 3D path whose plane has normal pnorm (no twist)"""
    pn = Vector(pnorm).normalized()
    rings = []
    for i, p in enumerate(path):
        a = Vector(path[max(i - 1, 0)])
        b = Vector(path[min(i + 1, len(path) - 1)])
        t = (b - a).normalized()
        b2 = t.cross(pn).normalized()
        rings.append([bm.verts.new(Vector(p) + (pn * math.cos(2 * math.pi * k / n + math.pi / n) + b2 * math.sin(2 * math.pi * k / n + math.pi / n)) * r)
                      for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def arch(c_out, c_in, z0, H, steps=18, p=0.7, lean=0.0):
    """a loop's centreline: from the foot at c_out up over and down to the foot at c_in (2D points in the loop's plane)"""
    pts = []
    mid, a = (c_out + c_in) / 2, (c_out - c_in) / 2
    for i in range(steps + 1):
        t = math.pi * i / steps
        ct, st = math.cos(t), math.sin(t)
        x = mid + a * math.copysign(abs(ct) ** p, ct)
        z = z0 + H * abs(st) ** p
        pts.append((x + lean * (z - z0), z))
    return pts


# ---------------------------------------------------------------- curvature: worn edges and recesses for the bronze
def curvature(ob, k0=35.0, k1=160.0):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    vals = []
    for v in bm.verts:
        n = v.normal
        s, c = 0.0, 0
        for e in v.link_edges:
            d = v.co - e.other_vert(v).co
            L2 = d.length_squared
            if L2 < 1e-12:
                continue
            s += 2 * n.dot(d) / L2
            c += 1
        vals.append(s / c if c else 0.0)
    bm.free()
    at = me.color_attributes.get('curv') or me.color_attributes.new('curv', 'FLOAT_COLOR', 'POINT')
    for i, kv in enumerate(vals):
        wear = min(1.0, max(0.0, (kv - k0) / (k1 - k0)))
        cav = min(1.0, max(0.0, (-kv - k0) / (k1 - k0)))
        at.data[i].color = (wear, cav, 0.0, 1.0)


# ---------------------------------------------------------------- the bronze
def bronze(name, seed=0, verd=0.7, wear=0.7, ao_dist=0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links.new
    b = N['Principled BSDF']
    b.inputs['Specular IOR Level'].default_value = 0.35

    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def maprange(src, a, b_, c=0.0, d=1.0):
        n = node('ShaderNodeMapRange', clamp=True)
        n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = a, b_
        n.inputs['To Min'].default_value, n.inputs['To Max'].default_value = c, d
        L(src, n.inputs['Value'])
        return n.outputs['Result']

    def math_(op, a, b_=None, clamp=True):
        n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b_)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def mixc(fac, a, b_):
        n = node('ShaderNodeMix', data_type='RGBA')
        L(fac, n.inputs[0]) if not isinstance(fac, float) else None
        for i, x in ((6, a), (7, b_)):
            if isinstance(x, str):
                n.inputs[i].default_value = lin(x)
            else:
                L(x, n.inputs[i])
        return n.outputs[2]

    def mixf(fac, a, b_):
        n = node('ShaderNodeMix', data_type='FLOAT')
        L(fac, n.inputs[0])
        n.inputs[2].default_value, n.inputs[3].default_value = a, b_
        return n.outputs[0]

    tc = node('ShaderNodeTexCoord')
    mp = node('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (seed * 1.37, seed * 0.71, seed * 2.13)
    L(tc.outputs['Object'], mp.inputs['Vector'])
    V = mp.outputs['Vector']

    def noise(scale, det=3.0, rough=0.55, vec=None):
        n = node('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = scale, det, rough
        L(vec or V, n.inputs['Vector'])
        return n.outputs['Fac']

    at = node('ShaderNodeAttribute', attribute_type='GEOMETRY', attribute_name='curv')
    sep = node('ShaderNodeSeparateColor')
    L(at.outputs['Color'], sep.inputs['Color'])
    wearv, cav = sep.outputs[0], sep.outputs[1]
    ao = node('ShaderNodeAmbientOcclusion', samples=16)
    ao.inputs['Distance'].default_value = ao_dist
    crev = maprange(ao.outputs['AO'], 0.9, 0.4)              # 0 open, 1 deep in a recess
    patch = maprange(noise(4.5, 4.0, 0.6), 0.47, 0.66)        # big blooms of green on the waist
    sv = node('ShaderNodeMapping')
    sv.inputs['Scale'].default_value = (9.0, 9.0, 1.2)
    L(V, sv.inputs['Vector'])
    streak = maprange(noise(3.0, 2.0, 0.5, sv.outputs['Vector']), 0.55, 0.75)      # run-off streaks down the body
    vm = math_('ADD', math_('MULTIPLY', cav, 1.1), math_('MULTIPLY', crev, 1.25))
    vm = math_('ADD', vm, math_('MULTIPLY', patch, 0.55))
    vm = math_('ADD', vm, math_('MULTIPLY', streak, 0.3))
    vm = math_('MULTIPLY', vm, verd)
    vmask = maprange(math_('ADD', vm, math_('MULTIPLY', noise(40.0, 2.0), 0.25, clamp=False)), 0.36, 0.70)
    wmask = maprange(math_('SUBTRACT', math_('MULTIPLY', wearv, 1.4 * wear), math_('MULTIPLY', vmask, 0.6)), 0.15, 0.7)
    mott = maprange(noise(7.0, 4.0, 0.62), 0.35, 0.68)
    base = mixc(mott, BRONZE_A, PATINA)
    base = mixc(maprange(noise(22.0, 3.0), 0.3, 0.75, 0.0, 0.5), base, BRONZE_B)
    vcol = mixc(maprange(noise(16.0, 3.0), 0.3, 0.7), VERD_A, VERD_B)
    col = mixc(vmask, base, vcol)
    col = mixc(wmask, col, BRIGHT)
    L(col, b.inputs['Base Color'])
    met = mixf(wmask, 0.0, 0.0)
    metn = met.node
    L(vmask, metn.inputs[0])
    metn.inputs[2].default_value, metn.inputs[3].default_value = 0.35, 0.0
    met2 = mixf(wmask, 0.0, 0.0)
    met2.node.inputs[3].default_value = 0.75
    L(met, met2.node.inputs[2])
    L(met2, b.inputs['Metallic'])
    ro = mixf(vmask, 0.58, 0.9)
    ro2 = mixf(wmask, 0.0, 0.38)
    L(ro, ro2.node.inputs[2])
    L(ro2, b.inputs['Roughness'])
    # cast pitting and a slightly uneven skin
    pits = maprange(noise(260.0, 2.0, 0.5), 0.68, 0.76, 0.0, 1.0)
    skin = noise(28.0, 3.0, 0.5)
    h = math_('ADD', math_('MULTIPLY', pits, -1.0, clamp=False), math_('MULTIPLY', skin, 0.6, clamp=False), clamp=False)
    bp = node('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.12, 0.001
    L(h, bp.inputs['Height'])
    L(bp.outputs['Normal'], b.inputs['Normal'])
    m['bronze'] = 1
    return m


def iron(name='bell_iron', col=IRON):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = 0.7
    b.inputs['Metallic'].default_value = 0.35
    return m


def _obj(name, bm, m, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me), coll)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    return ob


# ---------------------------------------------------------------- the bell
def build_bell(key, loc=(0, 0, 0), name=None, nseg=None, coll=None, detail=True):
    """build bell `key` hanging from its pivot (the top of the crown, where it is strapped to the beam) at `loc`.
       Returns dict(pivot, body, clapper (pivot empty of the clapper), R, h, top, Lc, d, psi_max, ...)"""
    sp = SPECS[key]
    name = name or key
    pts, r_out, R, h = section(sp)
    nseg = nseg or (72 if detail else 40)
    ch = sp['total'] - h                                       # crown height
    top = sp['total']
    m = bronze(name + '_bronze', sp['seed'], sp['verd'], sp['wear'], ao_dist=0.03 + 0.04 * R)
    mi = iron(name + '_iron')
    piv = bpy.data.objects.new(name + '_pivot', None)
    _link(piv, coll)
    piv.location = loc
    piv.empty_display_size = 0.2
    off = Vector((0, 0, -top))

    def adopt(ob):
        ob.parent = piv
        ob.location = off
        return ob
    body = _obj(name + '_body', revolve(name + '_body', pts, nseg), m, smooth=True, coll=coll)
    body.data.set_sharp_from_angle(angle=math.radians(48))
    adopt(body)
    curvature(body)
    # the relief: emblem on the front (-y), a plain cross on the back, the lettering band
    if detail:
        def mapper(u, v, w, z0=0.0, th0=0.0):
            z = z0 + v
            r = r_out(z) + w
            th = th0 + u / r_out(z0)
            return (r * math.sin(th), -r * math.cos(th), z)
        E = EMB_H * h
        rel = Relief()
        emblem(rel, E, sleeve_side=1)
        z0 = EMB_Z * h
        ob = rel.build(name + '_emblem', lambda u, v, w: mapper(u, v, w, z0, 0.0), m)
        adopt(ob)
        curvature(ob, 140.0, 420.0)
        rel = Relief()
        plain_cross(rel, E * 0.85)
        ob = rel.build(name + '_cross_back', lambda u, v, w: mapper(u, v, w, z0, math.pi), m)
        adopt(ob)
        curvature(ob, 60.0, 260.0)
        zb = (BAND[0] + BAND[1]) / 2 * h
        Hb = (BAND[1] - BAND[0]) * h
        rel = Relief()
        lettering(rel, 2 * math.pi * r_out(zb), Hb, sp['seed'])
        ob = rel.build(name + '_letters', lambda u, v, w: mapper(u, v, w, zb, 0.0), m)
        adopt(ob)
        curvature(ob, 60.0, 300.0)
    # the crown: a head boss, six canons round a central loop (in the y-z plane, at right angles to the beam along x)
    bm = bmesh.new()
    rh = 0.42 * R
    rt = max(0.008, 0.052 * R)                                # tube radius of a canon
    hb = 0.12 * ch
    seg = 20
    for k in range(seg):                                       # the boss: a low drum on the head
        pass
    cv = [bm.verts.new((rh * 0.78 * math.cos(2 * math.pi * k / seg), rh * 0.78 * math.sin(2 * math.pi * k / seg), h - 0.002)) for k in range(seg)]
    tv = [bm.verts.new((rh * 0.70 * math.cos(2 * math.pi * k / seg), rh * 0.70 * math.sin(2 * math.pi * k / seg), h + hb)) for k in range(seg)]
    for k in range(seg):
        bm.faces.new((cv[k], cv[(k + 1) % seg], tv[(k + 1) % seg], tv[k]))
    bm.faces.new(tv)
    zc = h + hb
    Hc = ch - hb - rt                                          # the loops' centreline height above the boss
    for k in range(6):
        a = math.radians(30 + 60 * k)
        e = Vector((math.cos(a), math.sin(a), 0))
        path2 = arch(rh * 0.62, rh * 0.16, zc - rt * 0.5, Hc * 0.86, p=0.62, lean=0.12)
        path = [tuple(e * x + Vector((0, 0, z))) for x, z in path2]
        sweep(bm, path, rt, 6, e.cross(Vector((0, 0, 1))))
    path2 = arch(rh * 0.30, -rh * 0.30, zc - rt * 0.5, Hc, p=0.55)
    path = [(0.0, x, z) for x, z in path2]
    sweep(bm, path, rt * 1.12, 6, (1, 0, 0))
    crown = _obj(name + '_crown', bm, m, smooth=True, coll=coll)
    crown.data.set_sharp_from_angle(angle=math.radians(35))
    adopt(crown)
    curvature(crown, 40.0, 220.0)
    # the clapper: an iron staple in the roof, a strap, a rod swelling to the ball, and a short flight below the lip
    zi = 0.957 * h
    Lc = zi - 0.088 * h                                        # pivot to ball centre
    rb = 0.135 * R
    cp = bpy.data.objects.new(name + '_clapper', None)
    _link(cp, coll)
    cp.parent = piv
    cp.location = (0, 0, zi - top)
    cp.empty_display_size = 0.05
    bm = bmesh.new()
    st = arch(0.035 * R, -0.035 * R, 0.0, -0.06 * R, steps=8, p=0.8)      # staple (hangs down from the roof)
    sweep(bm, [(0.0, x, z) for x, z in st], 0.009 * R + 0.002, 6, (1, 0, 0))
    lu = 0.10 * R                                              # a loop at the clapper's head
    loop = [(0.0, math.sin(2 * math.pi * i / 12) * lu * 0.5, -0.06 * R - lu * 0.5 + math.cos(2 * math.pi * i / 12) * lu * 0.5) for i in range(13)]
    sweep(bm, loop, 0.012 * R + 0.0015, 6, (1, 0, 0))
    z_a = -0.06 * R - lu
    prof = [(z_a, 0.036 * R), (-Lc * 0.55, 0.044 * R), (-Lc + rb * 1.1, 0.06 * R), (-Lc + rb * 0.6, rb * 0.82), (-Lc, rb),
            (-Lc - rb * 0.6, rb * 0.82), (-Lc - rb * 1.0, 0.05 * R), (-Lc - 0.22 * h, 0.04 * R), (-Lc - 0.24 * h, 0.06 * R),
            (-Lc - 0.265 * h, 0.001)]
    n = 10
    rings = []
    for z, r in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a_[k], b_[k], b_[(k + 1) % n], a_[(k + 1) % n]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cl = _obj(name + '_clapper_iron', bm, mi, smooth=True, coll=coll)
    cl.data.set_sharp_from_angle(angle=math.radians(50))
    cl.parent = cp
    # the reach: how far the clapper swings before the ball meets the sound bow
    zb_ = 0.088 * h
    psi = math.asin(min(0.99, (r_out(0.30 * h) * 0 + _inner_r(sp, zb_) - rb) / Lc))
    return dict(pivot=piv, body=body, clapper=cp, R=R, h=h, top=top, Lc=Lc, d=top - zi, psi_max=psi, rb=rb, crown_h=ch,
                key=key, mat=m, iron=mi)


def _inner_r(sp, z):
    R = sp['mouth'] / 2
    h = sp['total'] * (1 - sp['crown'])
    zn = z / h
    for (r0, z0), (r1, z1) in zip(INNER[::-1], INNER[::-1][1:]):
        if z0 <= zn <= z1:
            return (r0 + (r1 - r0) * (zn - z0) / max(1e-9, z1 - z0)) * R
    return INNER[-1][0] * R


# ---------------------------------------------------------------- the swing and the clapper's lag
def swing(info, nframes, fps, amp_deg=24.0, period=1.7, t_pull=0.0, ramp=1.2, damp_after=None, e=0.25, g=9.81):
    """the bell swings about its pivot (rotation about x) A(t) sin(2 pi (t - t_pull) / T); the clapper is a pendulum hung
       d below the pivot, simulated, stopped by the sound bow at +-psi_max with restitution e.
       Returns (bell angles, clapper angles relative to the bell, strike frames [(frame, side, speed)])"""
    d, Lc, psi = info['d'], info['Lc'], info['psi_max']
    A = math.radians(amp_deg)
    w = 2 * math.pi / period

    def th(t):
        if t < t_pull:
            return 0.0, 0.0, 0.0
        u = t - t_pull
        a = A * min(1.0, u / ramp) ** 1.5 if ramp > 0 else A
        if damp_after is not None and t > damp_after:
            a *= math.exp(-(t - damp_after) / 1.5)
        return a * math.sin(w * u), 0.0, 0.0
    dt = 1.0 / (fps * 40)
    phi, om = 0.0, 0.0
    tb, tc, strikes = [], [], []
    t = 0.0
    prev = [th(-dt)[0], th(0)[0]]
    for f in range(nframes):
        t_end = f / fps
        while t < t_end - 1e-12:
            t0 = th(t)[0]
            tp, tm = th(t + dt)[0], th(t - dt)[0]
            thd = (tp - tm) / (2 * dt)
            thdd = (tp - 2 * t0 + tm) / (dt * dt)
            acc = -(g * math.sin(phi) + d * thdd * math.cos(phi - t0) + d * thd * thd * math.sin(phi - t0)) / Lc
            acc -= 0.08 * (om - thd)                           # a little friction at the staple
            om += acc * dt
            phi += om * dt
            rel = phi - th(t + dt)[0]
            if abs(rel) > psi:
                side = 1 if rel > 0 else -1
                thd1 = (th(t + 2 * dt)[0] - t0) / (2 * dt)
                vrel = om - thd1
                phi = th(t + dt)[0] + side * psi
                if abs(vrel) > 0.25 and (not strikes or (t - strikes[-1][3]) > 0.15):
                    strikes.append((int(round((t + dt) * fps)), side, abs(vrel), t + dt))
                om = thd1 - e * vrel
            t += dt
        b_ = th(t_end)[0]
        tb.append(b_)
        tc.append(phi - b_)
    return tb, tc, [(f_, s_, round(v_, 2)) for f_, s_, v_, _ in strikes]


def key_swing(info, tb, tc, frames=None, step=1):
    piv, cp = info['pivot'], info['clapper']
    for f in (frames or range(0, len(tb), step)):
        piv.rotation_euler.x = tb[f]
        piv.keyframe_insert('rotation_euler', index=0, frame=f)
        cp.rotation_euler.x = tc[f]
        cp.keyframe_insert('rotation_euler', index=0, frame=f)


# ================================================================ the studio stills (run on its own)
def _studio(out, scale):
    mode = os.environ.get('BELLMODE', 'all')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = int(os.environ.get('SAMPLES', '48'))
    ee.use_gtao, ee.gtao_distance, ee.gtao_factor = True, 0.25, 1.2
    ee.use_ssr, ee.use_ssr_refraction = True, False
    ee.use_soft_shadows = True
    ee.shadow_cube_size, ee.shadow_cascade_size = '2048', '4096'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, scale
    sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'
    w = bpy.data.worlds.new('studio')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#d9cba6')
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
    # a cream cyclorama: floor, a curve, the wall
    bm = bmesh.new()
    prof = [(-8.0, 0.0)] + [(2.0 + 1.6 * math.sin(math.pi / 2 * i / 24), 1.6 - 1.6 * math.cos(math.pi / 2 * i / 24)) for i in range(25)] + [(3.6, 8.0)]
    W = 9.0
    rows = [[bm.verts.new((x, y, z)) for x in (-W, W)] for y, z in prof]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    cm = bpy.data.materials.new('cyc')
    cm.use_nodes = True
    cm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin('#e6d7b2')
    cm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
    cyc = _obj('cyc', bm, cm, smooth=True)

    def light(name, loc, aim, size, power, col):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.size, ld.energy, ld.color = size, power, col
        ob = _link(bpy.data.objects.new(name, ld))
        ob.location = loc
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return ob
    cam = _link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    sc.camera = cam

    def aim(pos, at, lens):
        cam.location = pos
        cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens

    def hanger(info, z_top):
        """an iron rod from the central loop up out of frame (studio only)"""
        bm_ = bmesh.new()
        p = info['pivot'].location
        sweep(bm_, [(p.x, p.y, z_top - 0.01), (p.x, p.y, 6.0)], 0.009, 6, (1, 0, 0))
        ob = _obj('hanger_' + info['key'], bm_, info['iron'], smooth=True)
        return ob

    def shot(path):
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('RENDERED', path, flush=True)

    jobs = []
    if mode in ('all', 'turn', 'detail', 'swing'):
        top = 1.45
        info = build_bell(HERO, (0, 0, top))
        hanger(info, top)
        light('key', (-2.4, -2.6, 2.6), (0, 0, top - 0.3), 1.6, 170, (1.0, 0.92, 0.8))
        light('fill', (2.8, -1.8, 1.1), (0, 0, top - 0.3), 3.0, 70, (0.8, 0.88, 1.0))
        light('rim', (1.4, 2.2, 2.4), (0, 0, top - 0.3), 1.2, 140, (1.0, 0.9, 0.75))
        zc = top - SPECS[HERO]['total'] * 0.52
        lip = top - SPECS[HERO]['total']
        if mode in ('all', 'turn'):
            for k in range(8):
                info['pivot'].rotation_euler.z = math.radians(-45 * k)
                aim((0, -2.05, zc + 0.30), (0, 0, zc - 0.01), 55)
                shot(os.path.join(out, f'hero_turn_{k * 45:03d}.png'))
            info['pivot'].rotation_euler.z = 0.0
        if mode in ('all', 'detail'):
            info['pivot'].rotation_euler.z = math.radians(-20)
            aim((-0.30, -0.80, lip + 0.30), (0, 0, lip + 0.245), 70)
            shot(os.path.join(out, 'hero_detail_emblem.png'))
            info['pivot'].rotation_euler.z = math.radians(-30)
            aim((0.0, -0.95, top + 0.30), (0, 0, top - 0.10), 70)
            shot(os.path.join(out, 'hero_detail_crown.png'))
            info['pivot'].rotation_euler.z = 0.0
            aim((0.05, -0.62, lip - 0.55), (0, 0, lip + 0.22), 30)
            shot(os.path.join(out, 'hero_detail_mouth.png'))
            # a quarter swing, the clapper lagging behind
            info['pivot'].rotation_euler = (math.radians(22), 0, math.radians(-90))
            info['clapper'].rotation_euler.x = -math.radians(16)
            aim((0, -2.55, zc + 0.38), (0, 0, zc - 0.02), 55)
            shot(os.path.join(out, 'hero_swing_pose.png'))
            info['pivot'].rotation_euler = (0, 0, 0)
            info['clapper'].rotation_euler.x = 0.0
        if mode == 'swing':
            fps = 12
            n = 36
            info['pivot'].rotation_euler.z = math.radians(-90)       # the swing runs across the frame
            tb, tc, strikes = swing(info, n, fps, amp_deg=38, period=1.3, t_pull=0.15, ramp=0.9)
            key_swing(info, tb, tc)
            print('STRIKES (frame at 12 fps, side, rel speed rad/s):', strikes, flush=True)
            with open(os.path.join(out, 'swing_strikes.txt'), 'w') as fh:
                fh.write('hero bell swing test, 12 fps, 36 frames: (frame, side, clapper speed rel. to bell, rad/s)\n')
                fh.write(repr(strikes) + '\n')
                fh.write('psi_max %.1f deg, clapper L %.3f m, d %.3f m\n' % (math.degrees(info['psi_max']), info['Lc'], info['d']))
            aim((0, -2.55, zc + 0.30), (0, 0, zc - 0.04), 50)
            sc.render.fps = fps
            sd = os.path.join(out, 'swing')
            os.makedirs(sd, exist_ok=True)
            for f in range(n):
                sc.frame_set(f)
                shot(os.path.join(sd, f'{f:04d}.png'))
    if mode in ('all', 'trio'):
        for ob in list(bpy.data.objects):
            if ob.name not in ('cyc', 'cam'):
                bpy.data.objects.remove(ob, do_unlink=True)
        top = 1.75
        xs = {'b1853': -1.05, 'b1889': 0.0, 'b1895': 0.95}
        infos = {}
        for k_, x in xs.items():
            infos[k_] = build_bell(k_, (x, 0, top), detail=True, nseg=56)
            hanger(infos[k_], top)
        light('key', (-3.0, -3.4, 3.2), (0, 0, 1.3), 2.2, 300, (1.0, 0.92, 0.8))
        light('fill', (3.6, -2.4, 1.4), (0, 0, 1.3), 3.5, 120, (0.8, 0.88, 1.0))
        light('rim', (1.6, 2.6, 2.8), (0, 0, 1.3), 1.6, 200, (1.0, 0.9, 0.75))
        cam = sc.camera
        aim((0.0, -3.6, 1.55), (-0.05, 0, 1.36), 37)
        shot(os.path.join(out, 'trio_front.png'))
        for k_, inf in infos.items():
            inf['pivot'].rotation_euler.z = math.radians(-35)
        aim((0.0, -3.6, 1.95), (-0.05, 0, 1.33), 37)
        shot(os.path.join(out, 'trio_34.png'))


if __name__ == '__main__':
    _argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    _root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    _studio(os.path.abspath(_argv[0] if _argv else os.path.join(_root, 'tests', 'ep3_preview', 'balangiga', 'bell')),
            int(_argv[1]) if len(_argv) > 1 else 50)
