# Ep 2: the life pass, shared. The techniques worked out on the Santiago set (santiago.py, Nov 27), lifted out so the
# other sets can use them: wind in foliage, hidden cloud-shadow casters, dust gusts, wheeling birds, small animals that
# trot or peck, rising embers, rain, a flickering light, and a gentle eased camera drift for the motion clips.
# Everything is keyed on twos (12 fps life in a 24 fps clip, like the rest of the sets) and held between keys.
#   L = {'__name__': 'life'}; exec(open('ep2/blender/life.py').read(), L)
#   L['setup'](sc, FPS, NK, empty=..., ico=..., cyl=..., mesh_from=..., ground=hfun)
import bpy, math, random
from mathutils import Vector

S = {}


def setup(sc, fps, nk, empty, ico, cyl, mesh_from, ground=None):
    S.update(sc=sc, fps=fps, nk=max(1, nk), empty=empty, ico=ico, cyl=cyl, mesh_from=mesh_from, ground=ground or (lambda x, y: 0.0))
    S['tq'] = [math.floor(f / fps * 12) / 12 for f in range(S['nk'])]
    S['kf'] = list(range(0, S['nk'], 2)) if S['nk'] > 1 else [0]


def const(ob, interp='CONSTANT'):
    for idb in (ob, getattr(ob, 'data', None)):
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


# ---------------------------------------------------------------- wind
def wind(ob, weight, amp, scale, speed, mid=0.42, axis='X', seed=0):
    """sway a mesh in the breeze: a Displace along `axis` by a drifting Clouds noise, weighted per vertex by
    weight(world point) (0 at the root, 1 at the tips). The noise field drifts downwind so gusts travel across"""
    if ob is None or ob.type != 'MESH':
        return
    vg = ob.vertex_groups.get('sway')
    if vg is None:
        vg = ob.vertex_groups.new(name='sway')
        mw = ob.matrix_world
        for v in ob.data.vertices:
            w = weight(mw @ v.co)
            if w > 0.001:
                vg.add([v.index], min(1.0, w), 'REPLACE')
    tex = bpy.data.textures.new(ob.name + '_wind', 'CLOUDS')
    tex.noise_scale, tex.noise_depth = scale, 1
    fld = S['empty'](ob.name + f'_windfield{seed}', (seed * 37.0, seed * 11.0, 0.0))
    for f in S['kf']:
        fld.location.x = seed * 37.0 - speed * S['tq'][f]
        fld.keyframe_insert('location', index=0, frame=f)
    const(fld)
    md = ob.modifiers.new(f'wind{seed}', 'DISPLACE')
    md.texture, md.texture_coords, md.texture_coords_object = tex, 'OBJECT', fld
    md.direction, md.vertex_group, md.strength, md.mid_level = axis, 'sway', amp, mid


def height_w(h, base=None, p=1.3):
    """a weight that grows with height over the ground: 0 at the ground, 1 at h metres"""
    g = S['ground']
    return lambda q: max(0.0, (q.z - (g(q.x, q.y) if base is None else base)) / h) ** p


def sway(ob, amp_deg, period, phase=0.0, axis=1, amp2=0.0):
    """rock an object about its origin (a lantern, a hanging thing, a crown of fronds), on twos"""
    if ob is None:
        return
    r0 = ob.rotation_euler.copy()
    for f in S['kf']:
        t = S['tq'][f]
        a = math.radians(amp_deg) * (math.sin(2 * math.pi * t / period + phase) + amp2 * math.sin(2 * math.pi * t / (period * 0.43) + phase * 2))
        ob.rotation_euler = r0
        ob.rotation_euler[axis] = r0[axis] + a
        ob.keyframe_insert('rotation_euler', index=axis, frame=f)
    const(ob)


# ---------------------------------------------------------------- cloud shadows
_CSM = {}


def shadow_mat():
    """a material that casts a shadow but is never seen: alpha 0 to every camera ray, opaque to the sun's shadow map
    (EEVEE legacy: CLIP blend, OPAQUE shadow)"""
    if 'm' in _CSM:
        return _CSM['m']
    csm = bpy.data.materials.new('cloud_shadow')
    csm.use_nodes = True
    nt = csm.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]     # (fetched after the removals: they can stale a node)
    lp, inv = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], inv.inputs[1])
    mixs, trn, dif = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeBsdfDiffuse')
    nt.links.new(inv.outputs[0], mixs.inputs['Fac'])
    nt.links.new(trn.outputs[0], mixs.inputs[1])
    nt.links.new(dif.outputs[0], mixs.inputs[2])
    nt.links.new(mixs.outputs[0], out.inputs['Surface'])
    csm.blend_method, csm.shadow_method = 'CLIP', 'OPAQUE'
    csm.alpha_threshold = 0.5
    _CSM['m'] = csm
    return csm


def cloud_shadows(specs, drift=(3.2, 0.8), lift=14.0, seed=77):
    """specs: (x, y, rx, ry) flat blobs `lift` m over the local ground, drifting `drift` m/s, seen only by the sun"""
    rcs = random.Random(seed)
    g = S['ground']
    out = []
    for k, (x, y, rx, ry) in enumerate(specs):
        zc = max(g(x + u * rx, y + v * ry) for u in (-1, 0, 1) for v in (-1, 0, 1)) + lift
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=6, radius=1.0, location=(x, y, zc))
        cs_ = bpy.context.active_object
        cs_.name = f'cloud_shadow{k}'
        cs_.scale = (rx, ry, 1.5)
        cs_.rotation_euler[2] = rcs.uniform(-0.5, 0.5)
        cs_.data.materials.append(shadow_mat())
        for f in S['kf']:
            cs_.location.x = x + drift[0] * S['tq'][f]
            cs_.location.y = y + drift[1] * S['tq'][f]
            cs_.keyframe_insert('location', frame=f)
        const(cs_)
        out.append(cs_)
    return out


# ---------------------------------------------------------------- dust, embers
def dust(FX, name, base, m, per, ph, n=7, r0=0.25, r1=1.9, rise=1.6, drift=(7.5, 1.5, 0.0), life=3.6, seed=60, t0=20.0):
    """small low puffs lifted off a road when a gust crosses it (a Plume gated by a gust envelope)"""
    pl = FX['Plume'](name, base, m, n=n, r0=r0, r1=r1, rise=rise, drift=drift, life=life, seed=seed)
    for f in S['kf']:
        t = t0 + S['tq'][f]
        g = max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 3
        for ob, ph_, wob, sz, side in pl.puffs:
            pos, r, fade = pl.state(t, ph_, wob, sz, side)
            ob.location, ob.scale, ob.color = pos, (r, r, r * 0.55), (1, 1, 1, fade * g)
            for dp in ('location', 'scale', 'color'):
                ob.keyframe_insert(dp, frame=f)
    for ob, *_ in pl.puffs:
        const(ob)
    return pl


def embers(name, box, n, m, rise=(5.0, 12.0), life=(1.6, 3.2), drift=(1.5, 0.6), size=0.09, seed=3):
    """sparks lifted off a fire: each rises and drifts downwind on its own loop, shrinking to nothing at the top (so the
    jump back to the fire is never seen). box = ((x0, x1), (y0, y1), (z0, z1)) where they are born. m: an emissive material"""
    rr = random.Random(seed)
    out = []
    for k in range(n):
        ob = S['mesh_from'](f'{name}{k}', [(0, 0, 0), (size, 0, size * 0.5), (size * 0.2, size * 0.5, size * 1.6)], [(0, 1, 2)], '#f2b84a')
        ob.data.materials.clear()
        ob.data.materials.append(m)
        b = Vector((rr.uniform(*box[0]), rr.uniform(*box[1]), rr.uniform(*box[2])))
        up, lf, ph = rr.uniform(*rise), rr.uniform(*life), rr.random()
        wob = rr.uniform(0, 6.28)
        for f in S['kf']:
            t = S['tq'][f]
            a = (t / lf + ph) % 1.0
            ob.location = b + Vector((drift[0] * lf * a + 0.4 * math.sin(t * 3 + wob), drift[1] * lf * a, up * a))
            s = max(0.001, (1 - a) ** 0.7 * (0.7 + 0.3 * math.sin(t * 17 + wob)))
            ob.scale = (s, s, s)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('scale', frame=f)
        const(ob)
        out.append(ob)
    return out


# ---------------------------------------------------------------- birds
def bird_mesh(name, col='#2b2725', span=1.5):
    s = span / 1.5
    return S['mesh_from'](name, [(-1.5 * s, 0, 0.35 * s), (-0.25 * s, 0.35 * s, 0), (-0.25 * s, -0.3 * s, 0), (0.25 * s, 0.35 * s, 0), (0.25 * s, -0.3 * s, 0),
                                 (1.5 * s, 0, 0.35 * s), (0, 0.55 * s, 0), (0, -0.6 * s, 0)],
                          [(0, 2, 1), (3, 4, 5), (1, 2, 4, 3), (1, 3, 6), (2, 7, 4)], col)


def wheel(name, centre, r, per, ph, col='#2b2725', span=1.5, bank=-14.0, flap=0.0):
    """a bird (a vulture, a hawk) wheeling about a centre: wings on an arm that turns. flap > 0 beats the wings (scale)"""
    piv = S['empty'](f'{name}_pivot', tuple(centre))
    b = bird_mesh(name, col, span)
    b.parent = piv
    b.location = (r, 0, 0)
    b.rotation_euler = (0, math.radians(bank), 0)
    nk = S['nk']
    for f in (0, max(1, nk - 1)):
        piv.rotation_euler = (0, 0, ph + 2 * math.pi * (f / S['fps']) / per)
        piv.keyframe_insert('rotation_euler', frame=f)
    const(piv, 'LINEAR')
    if flap:
        for f in S['kf']:
            b.scale = (1, 1, 1 + flap * math.sin(S['tq'][f] * 2 * math.pi * 3.0 + ph))
            b.keyframe_insert('scale', frame=f)
        const(b)
    return piv


def flyer(name, p0, p1, t0, t1, col='#3a3a3e', span=0.5, flap=0.9, rate=4.0):
    """a bird crossing on a straight line from p0 to p1 between t0 and t1 s, wings beating; hidden outside"""
    b = bird_mesh(name, col, span)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    b.rotation_euler[2] = math.atan2(d.y, d.x) - math.pi / 2
    for f in range(S['nk']):
        t = f / S['fps']
        u = (t - t0) / max(0.01, t1 - t0)
        b.location = p0 + d * min(1.0, max(0.0, u)) + Vector((0, 0, 0.3 * math.sin(u * 9)))
        b.keyframe_insert('location', frame=f)
    for f in S['kf']:
        t = S['tq'][f]
        b.scale = (1, 1, 1 + flap * math.sin(t * 2 * math.pi * rate))
        b.keyframe_insert('scale', frame=f)
        u = (t - t0) / max(0.01, t1 - t0)
        b.hide_render = not (0.0 <= u <= 1.0)
        b.keyframe_insert('hide_render', frame=f)
    const(b)
    return b


# ---------------------------------------------------------------- small animals
def _adopt(parent, before):
    for ob in set(bpy.data.objects) - before:
        if ob is not parent and ob.parent is None:
            ob.parent = parent


def dog(name, col='#b39470', scale=1.0):
    ico, cyl, empty = S['ico'], S['cyl'], S['empty']
    b4 = set(bpy.data.objects)
    ico(f'{name}_body', (0, 0, 0.42), 0.22, col, 1, (1.7, 0.75, 0.75))
    ico(f'{name}_head', (0.42, 0, 0.58), 0.13, col, 1, (1.3, 0.9, 0.9))
    cyl(f'{name}_snout', (0.5, 0, 0.55), (0.64, 0, 0.53), 0.06, 0.045, '#9c7f5e', n=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f'{name}_leg{sx}{sy}', (sx * 0.24, sy * 0.08, 0.38), (sx * 0.26, sy * 0.08, 0.0), 0.04, 0.03, col, n=4)
        cyl(f'{name}_ear{sx}', (0.38, sx * 0.07, 0.66), (0.36, sx * 0.09, 0.76), 0.035, 0.015, '#8d7254', n=3)
    cyl(f'{name}_tail', (-0.36, 0, 0.48), (-0.6, 0, 0.62), 0.03, 0.015, col, n=4)
    root = empty(name, (0, 0, 0))
    _adopt(root, b4)
    root.scale = (scale, scale, scale)
    return root


def chicken(name, col='#c9b08a', scale=1.0):
    """a hen: a round body, a tail, a head on a short neck with a red comb; +x is her front"""
    ico, cyl, empty = S['ico'], S['cyl'], S['empty']
    b4 = set(bpy.data.objects)
    ico(f'{name}_body', (0, 0, 0.2), 0.12, col, 1, (1.35, 0.95, 0.95))
    cyl(f'{name}_tail', (-0.12, 0, 0.24), (-0.2, 0, 0.36), 0.06, 0.02, col, n=4)
    for sy in (-1, 1):
        cyl(f'{name}_leg{sy}', (0.0, sy * 0.04, 0.12), (0.0, sy * 0.04, 0.0), 0.012, 0.01, '#c8a03a', n=3)
    hd = S['empty'](f'{name}_neck', (0.11, 0, 0.26))
    b5 = set(bpy.data.objects)
    ico(f'{name}_head', (0.13, 0, 0.36), 0.055, col, 1, (1.1, 0.9, 1.0))
    cyl(f'{name}_beak', (0.17, 0, 0.36), (0.22, 0, 0.35), 0.016, 0.004, '#d8a838', n=3)
    ico(f'{name}_comb', (0.13, 0, 0.415), 0.03, '#b8352a', 1, (1.2, 0.5, 0.8))
    _adopt(hd, b5)
    for ob in set(bpy.data.objects) - b5:
        if ob.parent is hd:
            ob.location = ob.location - hd.location
    root = empty(name, (0, 0, 0))
    _adopt(root, b4)
    root.scale = (scale, scale, scale)
    return root, hd


def trot(root, pts, t0, speed, hop=0.04, rate=2.2, face=True, vary=None):
    """move an animal (or a walker) along a polyline from t0 s at speed m/s, with a small bob; it waits at the end.
    vary=seed gives it its own pace (pace(): drift and pauses) and sets root['walk_rate'] / ['walk_phase']"""
    pts = [Vector((p[0], p[1], 0.0)) for p in pts]
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    L = sum(s[2] for s in segs)
    g = S['ground']
    PS = None
    if vary is not None:
        PS, rt = pace(speed, vary, t0)
        root['walk_rate'] = rt * random.Random(vary).uniform(0.95, 1.05)
        root['walk_phase'] = random.Random(vary + 1).uniform(0, 5)
    for f in range(S['nk']):
        t = f / S['fps']
        s = min(L, PS[f]) if PS else min(L, max(0.0, (t - t0) * speed))
        moving = 0 < s < L
        for a, b, l in segs:
            if s <= l or (a, b, l) == segs[-1]:
                p = a.lerp(b, min(1.0, s / max(l, 1e-6)))
                d = b - a
                break
            s -= l
        tq = S['tq'][f]
        root.location = (p.x, p.y, g(p.x, p.y) + (hop * abs(math.sin(tq * 2 * math.pi * rate)) if moving else 0.0))
        root.keyframe_insert('location', frame=f)
        if face:
            root.rotation_euler[2] = math.atan2(d.y, d.x)
            root.keyframe_insert('rotation_euler', index=2, frame=f)
    const(root)


def peck(root, neck, x, y, yaw0, seed, wander=0.6):
    """a hen about the yard: she pecks (the head dips), turns a little and takes a few steps now and then"""
    rr = random.Random(seed)
    g = S['ground']
    p = Vector((x, y, 0.0))
    yaw = yaw0
    t_next, mode, t_mode = rr.uniform(0.0, 1.5), 'stand', 0.0
    for f in S['kf']:
        t = S['tq'][f]
        if t >= t_next:
            mode = rr.choice(('peck', 'peck', 'step', 'stand'))
            t_mode, t_next = t, t + rr.uniform(0.6, 1.8)
            if mode == 'step':
                yaw += rr.uniform(-1.2, 1.2)
        if mode == 'step':
            p = p + Vector((math.cos(yaw), math.sin(yaw), 0)) * 0.08
            if (p - Vector((x, y, 0))).length > wander:
                yaw += math.pi * 0.8
        root.location = (p.x, p.y, g(p.x, p.y))
        root.rotation_euler[2] = yaw
        dip = mode == 'peck' and int((t - t_mode) * 12) % 3 != 2
        neck.rotation_euler[1] = 1.0 if dip else 0.0
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', index=2, frame=f)
        neck.keyframe_insert('rotation_euler', index=1, frame=f)
    const(root)
    const(neck)


def flicker(light, base, amp=0.08, seed=5, attr='energy'):
    """a flame's light breathing and guttering a little, on twos"""
    rr = random.Random(seed)
    for f in S['kf']:
        t = S['tq'][f]
        k = 1.0 + amp * (0.6 * math.sin(t * 7.3 + seed) + 0.4 * rr.uniform(-1, 1))
        setattr(light.data, attr, base * k)
        light.data.keyframe_insert(attr, frame=f)
    const(light)


# ---------------------------------------------------------------- rain
def rain(name, box, n, m, speed=9.0, length=0.5, slant=(0.6, 0.2), seed=11, width=0.012):
    """streaks falling through box ((x0, x1), (y0, y1), (z0, z1)): two stacked copies of one field of thin quads fall
    together and wrap by exactly the box's height, so the loop has no seam"""
    rr = random.Random(seed)
    (x0, x1), (y0, y1), (z0, z1) = box
    H = z1 - z0
    sl = Vector((slant[0], slant[1], -1.0)).normalized()
    vs, fs = [], []
    for k in range(n):
        p = Vector((rr.uniform(x0, x1), rr.uniform(y0, y1), rr.uniform(z0, z1)))
        L = length * rr.uniform(0.7, 1.3)
        side = Vector((width, 0, 0)) if abs(sl.x) < 0.5 else Vector((0, width, 0))
        i = len(vs)
        vs += [tuple(p - side), tuple(p + side), tuple(p + side + sl * L), tuple(p - side + sl * L)]
        fs.append((i, i + 1, i + 2, i + 3))
    obs = []
    for j in range(2):
        ob = S['mesh_from'](f'{name}{j}', vs, fs, '#c8d2d8')
        ob.data.materials.clear()
        ob.data.materials.append(m)
        obs.append(ob)
    for f in range(S['nk']):
        t = f / S['fps']
        dz = (speed * t) % H
        for j, ob in enumerate(obs):
            ob.location = (-sl.x / max(1e-3, -sl.z) * dz, -sl.y / max(1e-3, -sl.z) * dz, -dz + j * H)
            ob.keyframe_insert('location', frame=f)
    for ob in obs:
        const(ob)
    return obs


def drips(name, points, m, period=(0.7, 1.6), fall=1.2, seed=12, size=0.025):
    """drops falling off an edge: each drop falls `fall` m on its own loop, stretched as it goes, gone at the bottom"""
    rr = random.Random(seed)
    out = []
    for k, p in enumerate(points):
        ob = S['ico'](f'{name}{k}', tuple(p), size, '#cfd8dc', 1, (0.7, 0.7, 1.6))
        ob.data.materials.clear()
        ob.data.materials.append(m)
        per, ph = rr.uniform(*period), rr.random()
        for f in range(S['nk']):
            t = f / S['fps']
            a = (t / per + ph) % 1.0
            fa = max(0.0, (a - 0.55) / 0.45)            # it hangs and swells, then drops
            ob.location = (p[0], p[1], p[2] - fall * fa * fa)
            s = 0.4 + 0.6 * min(1.0, a / 0.55) if fa == 0 else (1.0 if fa < 0.95 else 0.001)
            ob.scale = (s, s, s * (1 + 2.5 * fa))
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('scale', frame=f)
        const(ob)
        out.append(ob)
    return out


# ---------------------------------------------------------------- the camera
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


def drift_cam(cam, tgt, p0, l0, p1, l1, lens0=None, lens1=None, n=None, ease_in=True):
    """a gentle camera move from (p0 looking at l0) to (p1 looking at l1) over the clip, eased (a sine ease, so it is
    already moving a little on the first frame and still moving a little on the last: the clip cuts in and out alive)"""
    n = n or S['nk']
    for ob in (cam, tgt):
        ob.animation_data_clear()
    cam.data.animation_data_clear()
    for f in range(n):
        u = f / max(1, n - 1)
        k = 0.5 - 0.5 * math.cos(math.pi * (0.08 + 0.84 * u)) if ease_in else u
        k = (k - (0.5 - 0.5 * math.cos(math.pi * 0.08))) / ((0.5 - 0.5 * math.cos(math.pi * 0.92)) - (0.5 - 0.5 * math.cos(math.pi * 0.08)))
        cam.location = Vector(p0).lerp(Vector(p1), k)
        tgt.location = Vector(l0).lerp(Vector(l1), k)
        cam.keyframe_insert('location', frame=f)
        tgt.keyframe_insert('location', frame=f)
        if lens0 is not None:
            cam.data.lens = math.exp(math.log(lens0) + (math.log(lens1 or lens0) - math.log(lens0)) * k)
            cam.data.keyframe_insert('lens', frame=f)
    for idb in (cam, tgt, cam.data):
        const(idb, 'LINEAR')


def recentre(ob):
    """move an object's origin to the middle of its vertices (to scale or rock it about itself)"""
    from mathutils import Matrix
    vs = [v.co for v in ob.data.vertices]
    if not vs:
        return ob
    c = sum(vs, Vector()) / len(vs)
    ob.data.transform(Matrix.Translation(-c))
    ob.location = ob.matrix_world @ c
    return ob


def bursts(obs, period=(5.0, 8.0), grow=0.9, seed=21):
    """shell bursts that bloom and thin away, one after another (soft_mat smoke reads the object colour's alpha)"""
    rr = random.Random(seed)
    for ob in obs:
        recentre(ob)
        per, ph = rr.uniform(*period), rr.random()
        for f in S['kf']:
            t = S['tq'][f]
            a = ((t / per) + ph) % 1.0
            tt = a * per
            k = 1.0 - (1.0 - min(1.0, tt / grow)) ** 3
            ob.scale = (0.15 + 0.85 * k,) * 3
            ob.color = (1, 1, 1, min(1.0, tt / 0.15) * (1.0 - max(0.0, (a - 0.45) / 0.55)) ** 1.2)
            ob.location.z += 0.0
            ob.keyframe_insert('scale', frame=f)
            ob.keyframe_insert('color', frame=f)
        const(ob)


def pace(speed, seed, t0=0.0, drift=0.08, pauses=0.35, nk=None):
    """a walker's own pace (Ellis, Nov 28: crowds never in lock step): distance walked at each frame, with the speed
    drifting a little (+-drift, two slow waves) and now and then a short pause (prob `pauses` per ~4 s). Returns
    (s per frame, rate) where rate is the cadence factor to give root['walk_rate'] (pace / stride, stride varied too)"""
    rr = random.Random(seed)
    nk = nk or S['nk']
    fps = S['fps']
    ph1, ph2, p1, p2 = rr.uniform(0, 6.28), rr.uniform(0, 6.28), rr.uniform(3.0, 5.0), rr.uniform(7.0, 11.0)
    stops, t = [], t0 + rr.uniform(1.0, 4.0)
    while t < nk / fps:
        if rr.random() < pauses:
            d = rr.uniform(0.5, 1.1)
            stops.append((t, t + d))
            t += d
        t += rr.uniform(3.0, 5.0)
    out, s = [], 0.0
    for f in range(nk):
        t = f / fps
        if t >= t0 and not any(a <= t < b for a, b in stops):
            s += speed * (1 + drift * (0.6 * math.sin(2 * math.pi * t / p1 + ph1) + 0.4 * math.sin(2 * math.pi * t / p2 + ph2))) / fps
        out.append(s)
    stride = rr.uniform(0.93, 1.07)
    return out, 1.0 / stride


def revary(root, seed, pauses=0.3, zfix=None):
    """give a walker already keyed on a straight line at a steady speed its own pace (pace()): same line, the speed
    drifting, a pause now and then, its own cadence and phase. zfix(x, y) sets the feet's height (default: as keyed)"""
    ad = root.animation_data
    if not ad or not ad.action:
        return
    fc = {(c.data_path, c.array_index): c for c in ad.action.fcurves}
    if ('location', 0) not in fc:
        return
    nk = S['nk']
    p0 = Vector([fc[('location', i)].evaluate(0) if ('location', i) in fc else root.location[i] for i in range(3)])
    p1 = Vector([fc[('location', i)].evaluate(nk - 1) if ('location', i) in fc else root.location[i] for i in range(3)])
    d = p1 - p0
    d.z = 0
    L = d.length
    if L < 0.2:
        return
    # when did it start moving? (the first frame it has left p0)
    t0 = 0.0
    for f in range(nk):
        if (Vector([fc[('location', i)].evaluate(f) if ('location', i) in fc else root.location[i] for i in range(3)]) - p0).length > 0.01:
            t0 = max(0.0, (f - 2) / S['fps'])
            break
    speed = L / max(0.5, (nk - 1) / S['fps'] - t0)
    PS, rt = pace(speed, seed, t0, pauses=pauses)
    for c in list(ad.action.fcurves):
        if c.data_path == 'location':
            ad.action.fcurves.remove(c)
    dn = d.normalized()
    for f in range(nk):
        p = p0 + dn * min(PS[f], L * 1.15)
        if zfix:
            p.z = zfix(p.x, p.y)
        root.location = p
        root.keyframe_insert('location', frame=f)
    const(root)
    root['walk_rate'] = rt
    root['walk_phase'] = random.Random(seed + 7).uniform(0, 5)
