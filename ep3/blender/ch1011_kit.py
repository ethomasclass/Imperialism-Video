# Ep 3 ch 10-11: shared pieces for balangiga_ch10.py (exec'd from balangiga.py behind CH10=1) and batangas.py. Exec'd
# INTO the scene's namespace, so it reads the scene's sc, mat, lin, ico, cyl, empty, FPS, NK, TQ, KF. Every name it adds
# carries a k_ / K prefix (or is unique to this kit) so nothing in balangiga.py is shadowed.
#   KB                    allentown_kit's mesh builder (box, obox, beam, cyl, ico, lathe, torus, poly, build)
#   k_rope, k_coil        straight-span keyed ropes (three-strand profile) and floor coils (allentown_kit)
#   k_soft_mat, k_plane   soft round cards for puffs / smoke / glow (allentown_kit)
#   fkeys                 fast per-frame keys
#   Cards: kset(), kcard_mesh(), Fig(...)  flat sprite cards built here (one object per drawing, keyed per frame:
#                         feet, drawing, cross-fades, mirror, breath, in-plane lean, tint), with pixel -> world mapping
#   carabao_walk()        the Ep 2 carabao re-legged (two segments a leg, IK from the distance walked: no hoof slide)
#   cart3d()              the plank-wheeled carabao cart (wheel turn locked to travel), with the family's load
#   sibley(), leanto(), fire3(), smoke_thread(), puff()
# CARD_CAM(f) -> (position, forward, right, up) must be set by the scene before Fig.bake().
import bpy, bmesh, math, os, random, json, zlib
from mathutils import Vector, Matrix, Euler

AK = {'sc': sc, 'mat': mat, 'lin': lin, 'FPS': FPS, '__name__': 'allentown_kit'}
exec(compile(open(os.path.join(HERE, 'allentown_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'allentown_kit.py'), 'exec'), AK)
KB, k_soft_mat, k_plane, k_bake, k_bake_obj, k_rope, k_coil, k_smooth = (AK[n] for n in ('MB', 'soft_mat', 'plane', 'bake', 'bake_obj', 'rope', 'coil', 'smooth'))
k_emit_mat = AK['emit_mat']


def _kb_build(s, name, parent=None):
    """(allentown_kit's build set the material indices AFTER me.validate(), which drops degenerate faces and shifted every
    later face's material: the B3 street came out banana-green. Here the indices go in first, validate keeps them aligned)"""
    if not s.f:
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata(s.v, [], s.f)
    for c in s.cols:
        me.materials.append(mat(c) if isinstance(c, str) else c)
    me.polygons.foreach_set('material_index', s.m[:len(me.polygons)])
    me.validate()
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


KB.build = _kb_build
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')


def k_ease(t, a0=0.0, a1=0.0):
    """an ease from 0 to 1 over t in 0..1 that keeps a fraction of its mean speed at each end (a0 at the start, a1 at the
    end: 0 = a full stop, 1 = linear). Cubic Hermite with end slopes a0, a1 (in units of the mean speed)."""
    t = min(1.0, max(0.0, t))
    h10, h01, h11 = t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
    return h10 * a0 + h01 + h11 * a1


def fkeys(idb, path, index, vals, frames=None, interp='CONSTANT', squeeze=True):
    """fast keys: one value per frame (frames default 0..len-1); CONSTANT keys only where the value changes"""
    frames = list(range(len(vals))) if frames is None else frames
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    pts, last = [], None
    for f, v in zip(frames, vals):
        v = float(v)
        if not squeeze or interp != 'CONSTANT' or last is None or abs(v - last) > 1e-7:
            pts.append((f, v))
            last = v
    fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set('co', [c for p in pts for c in p])
    fc.keyframe_points.foreach_set('interpolation', [{'CONSTANT': 0, 'LINEAR': 1, 'BEZIER': 2}[interp]] * len(pts))
    fc.update()


def kquad(name, c, right, up, w, h, m, uv=True):
    c, right, up = Vector(c), Vector(right).normalized(), Vector(up).normalized()
    vs = [c - right * w / 2 - up * h / 2, c + right * w / 2 - up * h / 2, c + right * w / 2 + up * h / 2, c - right * w / 2 + up * h / 2]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    if uv:
        ul = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


# ================================================================================================= cards
SET_H = {'us_c9': 1.72, 'bal_man': 1.70, 'ba_man': 1.68, 'ba_woman': 1.57, 'ba_child': 1.10}
# one cycle (two steps) of each walk kit, metres: measured from the widest contact cell (toe to toe) x 2
STRIDE_K = {'us_c9': 1.25, 'bal_man': 1.2, 'ba_man': 1.22, 'ba_woman': 1.0, 'ba_child': 0.86}
_KSETS, _KMAT, _KME = {}, {}, {}
KFIGS = {}


def kset(name):
    if name not in _KSETS:
        d = os.path.join(SPR, 'c_' + name)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        sp = st.get('stand_h') or cells[st['stand']]['h']
        _KSETS[name] = (d, st, cells, float(sp))
    return _KSETS[name]


def kcard_mat(name, cell, path=None):
    key = (name, cell)
    if key not in _KMAT:
        d, st, cells, sp = kset(name)
        img = bpy.data.images.load(path or os.path.join(d, cell + '.png'), check_existing=True)
        m = bpy.data.materials.new(f'card_{name}_{cell}')
        m.use_nodes = True
        nt = m.node_tree
        N_, L_ = nt.nodes, nt.links
        b = N_['Principled BSDF']
        t = N_.new('ShaderNodeTexImage')
        t.name = 'sprite'
        t.image = img
        t.interpolation = 'Cubic'
        t.extension = 'CLIP'
        oi = N_.new('ShaderNodeObjectInfo')
        tint = N_.new('ShaderNodeMixRGB')
        tint.name = 'tint'
        tint.blend_type = 'MULTIPLY'
        tint.inputs['Fac'].default_value = 1.0
        L_.new(t.outputs['Color'], tint.inputs['Color1'])
        L_.new(oi.outputs['Color'], tint.inputs['Color2'])
        L_.new(tint.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        em = N_.new('ShaderNodeEmission')
        L_.new(tint.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.45
        add = N_.new('ShaderNodeAddShader')
        L_.new(b.outputs['BSDF'], add.inputs[0])
        L_.new(em.outputs['Emission'], add.inputs[1])
        tr = N_.new('ShaderNodeBsdfTransparent')
        mix = N_.new('ShaderNodeMixShader')
        am = N_.new('ShaderNodeMath')
        am.operation = 'MULTIPLY'
        L_.new(t.outputs['Alpha'], am.inputs[0])
        L_.new(oi.outputs['Alpha'], am.inputs[1])
        L_.new(am.outputs[0], mix.inputs['Fac'])
        L_.new(tr.outputs['BSDF'], mix.inputs[1])
        L_.new(add.outputs['Shader'], mix.inputs[2])
        L_.new(mix.outputs['Shader'], N_['Material Output'].inputs['Surface'])
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
        m.use_backface_culling = False
        _KMAT[key] = (m, img.size[0], img.size[1])
    return _KMAT[key]


def kcard_h(name, cell):
    d, st, cells, sp = kset(name)
    return SET_H[name] * cells[cell]['h'] / sp


def kcard_mesh(name, cell, size=1.0, path=None):
    key = (name, cell, round(size, 3))
    if key not in _KME:
        m, W, H = kcard_mat(name, cell, path)
        h = kcard_h(name, cell) * size
        w = h * W / H
        me = bpy.data.meshes.new(f'cm_{name}_{cell}')
        me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        me.materials.append(m)
        me['W'], me['H'], me['w'], me['h'] = W, H, w, h
        _KME[key] = me
    return _KME[key]


def k_bearing(face_dir, foot, f):
    """the drawn-bearing convention (set.json pose_bearings): 0 facing the lens, -90 profile facing image right, +90
    facing image left (the mirrored profile), 180 the back"""
    p, fw, rt, up = CARD_CAM(f)
    C = (p - foot).to_2d().normalized()
    F = Vector(face_dir).to_2d().normalized()
    R = rt.to_2d().normalized()
    return math.degrees(math.atan2(-F.dot(R), F.dot(C)))


def k_pick(name, group, b):
    """(cell, mirror) of a pose group nearest to bearing b"""
    st = kset(name)[1]
    opts = st.get('pose_bearings', {}).get(group) or (st.get('turn') if group == 'stand' else None)
    best = min(opts, key=lambda o: abs((b - o[0] + 180) % 360 - 180))
    return best[1], bool(best[2]), abs((b - best[0] + 180) % 360 - 180)


def k_faces(name, cell):
    return kset(name)[1].get('faces', {}).get(cell, 'right')


class Fig:
    """a flat card person. cells(f) -> [(cell, mirror, alpha), ...] (the drawings showing at frame f, cross-fades as two
    entries); foot(f) -> Vector; yaw: None (turn to the lens every frame) | a fixed card yaw (radians, the card's -y toward
    the lens at that yaw: a LOCKED card) | a function f -> yaw; lean(f) -> degrees in the card's plane about the feet
    (+ = the top toward image right); bob(f) -> metres; sz(f) -> vertical scale (breath). tint (r, g, b) multiplies the
    drawing (Object colour). size scales the card."""

    def __init__(s, nm, name, cells, foot, yaw=None, lean=None, bob=None, sz=None, size=1.0, tint=(1, 1, 1), nf=None, path_over=None):
        s.nm, s.name, s.size = nm, name, size
        nf = nf or NK
        plan = [cells(f) for f in range(nf)]
        used = []
        for p in plan:
            for c, mi, a in p:
                if c not in used:
                    used.append(c)
        s.obs = {}
        for c in used:
            me = kcard_mesh(name, c, size, (path_over or {}).get(c))
            ob = bpy.data.objects.new(f'card_{nm}_{c}', me)
            sc.collection.objects.link(ob)
            ob.color = (tint[0], tint[1], tint[2], 1.0)
            s.obs[c] = ob
        s.M = []
        s.show = []
        vals = {c: dict(x=[], y=[], z=[], rx=[], ry=[], rz=[], sx=[], sz=[], a=[], hide=[]) for c in used}
        for f in range(nf):
            ft = foot(f)
            if yaw is None:
                p_ = CARD_CAM(f)[0]
                to_c = p_ - ft
                yw = math.atan2(to_c.y, to_c.x) + math.pi / 2
            elif callable(yaw):
                yw = yaw(f)
            else:
                yw = yaw
            ln = math.radians(lean(f)) if lean else 0.0
            dz = bob(f) if bob else 0.0
            szz = sz(f) if sz else 1.0
            cur = {c: (mi, a) for c, mi, a in plan[f]}
            show = [(c, mi, a) for c, mi, a in plan[f] if a > 0]
            s.show.append(show)
            # the card's matrix (unmirrored): feet at ft, yaw about z, then the in-plane lean about the local y axis
            M = Matrix.Translation(ft + Vector((0, 0, dz))) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Rotation(ln, 4, 'Y') @ Matrix.Diagonal((1, 1, szz, 1))
            s.M.append(M)
            for c in used:
                v = vals[c]
                mi, a = cur.get(c, (False, 0.0))
                v['x'].append(M[0][3]); v['y'].append(M[1][3]); v['z'].append(M[2][3])
                v['rx'].append(0.0); v['ry'].append(ln); v['rz'].append(yw)
                v['sx'].append(-1.0 if mi else 1.0); v['sz'].append(szz)
                v['a'].append(a); v['hide'].append(1.0 if a <= 0.0 else 0.0)
        for c, ob in s.obs.items():
            v = vals[c]
            for path_, idx, key, ip in (('location', 0, 'x', 'LINEAR'), ('location', 1, 'y', 'LINEAR'), ('location', 2, 'z', 'LINEAR'),
                                        ('rotation_euler', 1, 'ry', 'LINEAR'), ('rotation_euler', 2, 'rz', 'LINEAR'),
                                        ('scale', 0, 'sx', 'CONSTANT'), ('scale', 2, 'sz', 'LINEAR'), ('color', 3, 'a', 'CONSTANT'),
                                        ('hide_render', 0, 'hide', 'CONSTANT')):
                vv = v[key]
                if all(abs(x - vv[0]) < 1e-7 for x in vv):
                    if path_ == 'hide_render':
                        ob.hide_render = bool(vv[0])
                    elif path_ == 'color':
                        ob.color[3] = vv[0]
                    else:
                        getattr(ob, path_)[idx] = vv[0]
                    continue
                fkeys(ob, path_, idx, vv, interp=ip, squeeze=(ip == 'CONSTANT'))
        KFIGS[nm] = s

    def world(s, f, cell, px, py):
        """an image pixel (x right, y down, in the UNMIRRORED drawing) of `cell` -> world, at frame f (the mirror applies)"""
        me = s.obs[cell].data
        W, H, w, h = me['W'], me['H'], me['w'], me['h']
        mi = next((m_ for c, m_, a in s.show[f] if c == cell), False)
        lx = (px - W / 2) * w / W
        loc = Vector((-lx if mi else lx, 0.0, (H - py) * h / H))
        return s.M[f] @ loc

    def top(s, f):
        c = s.show[f][0][0] if s.show[f] else next(iter(s.obs))
        return s.M[f] @ Vector((0, 0, s.obs[c].data['h']))


def k_hold(cell, mirror=False):
    return lambda f: [(cell, mirror, 1.0)]


def k_steps(beats, xf=3):
    """beats [(frame, cell, mirror)], first at frame <= 0: a pose that changes on the listed frames with an xf-frame
    cross-fade (the v3 crossfade)"""
    beats = sorted(beats, key=lambda b: b[0])

    def fn(f):
        i = max([k for k, b in enumerate(beats) if b[0] <= f] or [0])
        c, m_ = beats[i][1], beats[i][2]
        if i > 0 and f - beats[i][0] < xf:
            k_ = f - beats[i][0]
            a = (k_ + 1) / (xf + 1)
            pc, pm = beats[i - 1][1], beats[i - 1][2]
            if pc == c:
                return [(c, m_, 1.0)]
            return [(pc, pm, 1.0 - k_ / xf), (c, m_, a)]
        return [(c, m_, 1.0)]
    return fn


def k_walk(name, kit, foot, mirror, phase=0.0, stride=None, twos=True, order=None):
    """the drawing of a walk kit picked from the distance walked (no foot slide): kit = the list of cells in cycle order"""
    stride = stride or STRIDE_K.get(name, 1.2)
    D = [0.0]
    for f in range(1, NK + 2):
        D.append(D[-1] + (foot(f) - foot(f - 1)).to_2d().length)
    seq = order or kit

    def fn(f):
        fq = f - (f % 2) if twos else f
        fq = max(0, fq)
        k = int(math.floor((D[min(fq, len(D) - 1)] / stride + phase) * len(seq))) % len(seq)
        return [(seq[k], mirror, 1.0)]
    return fn


def k_line(p0, p1, t0, speed, zf=None):
    """a straight walk from p0 at frame t0 (negative = already walking) at speed m/s"""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()

    def P(f):
        q = p0 + d * ((f - t0) / FPS * speed)
        if zf:
            q.z = zf(q.x, q.y)
        return q
    return P


def k_breath(nm, amp=None, per=None):
    r_ = random.Random(zlib.crc32(nm.encode()))
    a, T, ph = amp or r_.uniform(0.004, 0.008), per or r_.uniform(2.8, 4.2), r_.uniform(0, 6.28)
    return lambda f: 1.0 + a * math.sin(2 * math.pi * TQ[min(f, len(TQ) - 1)] / T + ph)


# ================================================================================================= life bits
def k_smoke_thread(name, base, h, lean=(0.0, 0.0), w0=0.12, w1=0.9, col='#8a8580', alpha=0.35, n=6, seed=0, rise=0.25, sway=0.25):
    """a thin rising smoke thread: n soft cards stacked up a leaning column, each drifting up and fading, recycled (keyed
    on twos), facing the lens each frame"""
    r_ = random.Random(seed)
    m = k_soft_mat(name + '_m', col, alpha=alpha, edge=0.55, noise=0.5)
    obs = []
    for k in range(n):
        ob = k_plane(f'{name}_{k}', 1.0, 1.0, m)
        ob.color = (1, 1, 1, 1)
        ph = k / n
        X, Y, Z, S, A, R = [], [], [], [], [], []
        for f in range(NK):
            t = TQ[min(f, len(TQ) - 1)]
            u = (ph + t * rise / h * 1.0) % 1.0
            z = base[2] + u * h
            x = base[0] + lean[0] * u * h + sway * math.sin(2 * math.pi * (t * 0.13 + u * 0.8) + seed + k) * u
            y = base[1] + lean[1] * u * h + sway * 0.6 * math.cos(2 * math.pi * (t * 0.11 + u * 0.7) + seed * 2 + k) * u
            w = w0 + (w1 - w0) * u
            X.append(x); Y.append(y); Z.append(z); S.append(w)
            A.append(math.sin(math.pi * min(1.0, u * 1.15)) ** 1.2)
            p_ = CARD_CAM(f)[0]
            R.append(math.atan2(p_.y - y, p_.x - x) + math.pi / 2)
        KF2 = list(range(0, NK, 2))
        for path_, idx, vv in (('location', 0, X), ('location', 1, Y), ('location', 2, Z), ('scale', 0, S), ('scale', 2, [s_ * 1.7 for s_ in S]),
                               ('color', 3, A), ('rotation_euler', 2, R)):
            fkeys(ob, path_, idx, [vv[f] for f in KF2], frames=KF2, interp='CONSTANT', squeeze=False)
        obs.append(ob)
    return obs


def k_puffs(name, events, col='#d8c9a6', alpha=0.45, r0=0.05, r1=0.28, life=10, drift=(-0.25, 0.0, 0.08), seed=0):
    """dust puffs: events [(frame, Vector)]: 3 soft discs growing and fading over `life` frames, drifting; one pool of cards
    reused round-robin (on ones)"""
    m = k_soft_mat(name + '_m', col, alpha=alpha, edge=0.6, noise=0.35)
    r_ = random.Random(seed)
    pool = []
    NP = 18
    for k in range(NP):
        ob = k_plane(f'{name}_{k}', 1.0, 1.0, m)
        pool.append(dict(ob=ob, X=[0.0] * NK, Y=[0.0] * NK, Z=[-50.0] * NK, S=[0.01] * NK, A=[0.0] * NK, R=[0.0] * NK))
    slot = 0
    for f0, p in sorted(events, key=lambda e: e[0]):
        for j in range(3):
            P = pool[slot % NP]
            slot += 1
            off = Vector((r_.uniform(-0.08, 0.08), r_.uniform(-0.08, 0.08), r_.uniform(0.0, 0.05)))
            gr = r_.uniform(0.8, 1.2)
            for k in range(life + 2):
                f = f0 + j + k
                if not (0 <= f < NK):
                    continue
                u = k / life
                q = Vector(p) + off + Vector(drift) * (k / FPS) * 1.0
                P['X'][f], P['Y'][f], P['Z'][f] = q.x, q.y, q.z + (r0 + (r1 - r0) * u) * gr * 0.4
                P['S'][f] = (r0 + (r1 - r0) * math.sqrt(min(1.0, u))) * gr
                P['A'][f] = max(0.0, (1.0 - u)) * (0.6 + 0.4 * (j == 0))
                cp = CARD_CAM(f)[0]
                P['R'][f] = math.atan2(cp.y - q.y, cp.x - q.x) + math.pi / 2
    for P in pool:
        ob = P['ob']
        for path_, idx, vv in (('location', 0, P['X']), ('location', 1, P['Y']), ('location', 2, P['Z']), ('scale', 0, P['S']),
                               ('scale', 2, P['S']), ('color', 3, P['A']), ('rotation_euler', 2, P['R'])):
            fkeys(ob, path_, idx, vv, interp='LINEAR', squeeze=False)
    return pool


def k_fire(name, c, seed=0, light=True, power=40.0, col=(1.0, 0.55, 0.25), stones=True, mb=None):
    """a three-stone cooking fire: the stones, a few sticks, an emissive flame (flicker on twos) and a point light"""
    r_ = random.Random(seed)
    c = Vector(c)
    own = mb is None
    mb = mb or KB()
    if stones:
        for k in range(3):
            a = 2 * math.pi * k / 3 + r_.uniform(-0.3, 0.3)
            mb.ico((c.x + 0.2 * math.cos(a), c.y + 0.2 * math.sin(a), c.z + 0.06), 0.09, '#5b554e', sq=(1.1, 0.9, 0.8), seed=seed * 7 + k, jit=0.2)
        for k in range(4):
            a = r_.uniform(0, 6.28)
            mb.cyl(c + Vector((0.32 * math.cos(a), 0.32 * math.sin(a), 0.03)), c + Vector((0.02 * math.cos(a), 0.02 * math.sin(a), 0.1)), 0.022, 0.018, '#3a2a1e', n=5)
        mb.ico((c.x, c.y, c.z + 0.01), 0.16, '#2a2522', sq=(1, 1, 0.15), seed=seed)
    if own:
        mb.build(name + '_stones')
    fm = k_emit_mat(name + '_flame', '#ffae4a', 6.0)
    fl = bpy.data.objects.new(name + '_flame', bpy.data.meshes.new(name + '_flame'))
    sc.collection.objects.link(fl)
    vs, fs = [], []
    for k in range(3):
        a = r_.uniform(0, 6.28)
        h_ = r_.uniform(0.22, 0.38)
        b0 = len(vs)
        vs += [(0.08 * math.cos(a), 0.08 * math.sin(a), 0.0), (-0.08 * math.cos(a), -0.08 * math.sin(a), 0.0), (0.0, 0.0, h_)]
        fs.append((b0, b0 + 1, b0 + 2))
        a += 1.57
        b0 = len(vs)
        vs += [(0.07 * math.cos(a), 0.07 * math.sin(a), 0.0), (-0.07 * math.cos(a), -0.07 * math.sin(a), 0.0), (0.0, 0.0, h_ * 0.8)]
        fs.append((b0, b0 + 1, b0 + 2))
    fl.data.from_pydata(vs, [], fs)
    fl.data.materials.append(fm)
    fl.location = c + Vector((0, 0, 0.04))
    KF2 = list(range(0, NK, 2))
    fkeys(fl, 'scale', 2, [0.75 + 0.45 * abs(math.sin(f * 1.7 + seed) * math.cos(f * 0.6 + seed * 2)) for f in KF2], frames=KF2)
    fkeys(fl, 'rotation_euler', 2, [r_.uniform(0, 6.28) for f in KF2], frames=KF2)
    lt = None
    if light:
        ld = bpy.data.lights.new(name + '_lt', 'POINT')
        ld.color, ld.shadow_soft_size = col, 0.15
        ld.use_shadow = False
        lt = bpy.data.objects.new(name + '_lt', ld)
        sc.collection.objects.link(lt)
        lt.location = c + Vector((0, 0, 0.35))
        fkeys(ld, 'energy', 0, [power * (0.78 + 0.32 * abs(math.sin(f * 1.3 + seed))) for f in KF2], frames=KF2)
    return fl, lt


# ================================================================================================= the walking carabao
G_BUF, G_BUF2, MUDC, HORN = '#4d4a49', '#45423f', '#6e6153', '#3a342e'
CB_LEGS = {'LF': (-0.3, 0.72), 'RF': (0.3, 0.72), 'LH': (-0.3, -0.78), 'RH': (0.3, -0.78)}
CB_PHASE = {'LH': 0.0, 'LF': 0.25, 'RH': 0.5, 'RF': 0.75}       # the lateral sequence walk (quarter-cycle offsets)
CB_U, CB_L = 0.52, 0.47                                          # upper / lower leg lengths (hip 0.98 m above the hoof)


def carabao_model(name, seed=11):
    """the Ep 2 water buffalo (ph_town.py carabao()) with two-segment legs: per leg a hip / shoulder pivot and a knee /
    hock pivot (local +y = forward, faces +y). Returns the root and its parts."""
    b4 = set(bpy.data.objects)
    root = empty(name, (0, 0, 0))
    body = empty(name + '_body', (0, 0, 0), parent=root)
    parts = [ico(name + '_barrel', (0, 0, 1.0), 0.62, G_BUF, 2, (0.88, 1.8, 0.8), seed=seed),
             ico(name + '_hump', (0, 0.62, 1.3), 0.42, G_BUF, 1, (1.0, 1.1, 0.62), seed=seed + 1),
             ico(name + '_rump', (0, -0.8, 1.12), 0.4, G_BUF, 1, (1.15, 0.9, 0.8), seed=seed + 2),
             ico(name + '_belly', (0, 0.0, 0.66), 0.5, MUDC, 1, (0.85, 1.5, 0.42), seed=seed + 3),
             cyl(name + '_neck', (0, 0.9, 1.2), (0, 1.38, 1.08), 0.34, 0.27, G_BUF, n=7)]
    for p in parts:
        p.parent = body
    head = empty(name + '_headpiv', (0, 1.32, 1.12), parent=body)
    hp = [ico(name + '_head', (0, 0.42, -0.16), 0.28, G_BUF2, 1, (0.85, 1.45, 0.85), seed=seed + 4),
          ico(name + '_muzzle', (0, 0.78, -0.34), 0.17, '#4a4644', 1, (1.05, 0.9, 0.8), seed=seed + 5)]
    for sx in (-1, 1):
        pts_ = [(sx * 0.14, 0.3, 0.1), (sx * 0.48, 0.26, 0.2), (sx * 0.8, 0.06, 0.24), (sx * 0.96, -0.24, 0.16), (sx * 0.86, -0.52, 0.06)]
        for k in range(4):
            hp.append(cyl(f'{name}_horn{sx}{k}', pts_[k], pts_[k + 1], 0.085 - 0.018 * k, 0.085 - 0.018 * (k + 1), HORN, n=6))
    for o in hp:
        o.parent = head
    ears = []
    for sx in (-1, 1):
        ear = empty(f'{name}_earpiv{sx}', (sx * 0.24, 0.2, -0.02), parent=head)
        ico(f'{name}_ear{sx}', (sx * 0.14, 0.0, 0.0), 0.11, G_BUF2, 1, (1.6, 0.4, 0.8), seed=seed + 6, parent=ear)
        ears.append(ear)
    # the nose ring
    ring = cyl(name + '_ring', (-0.04, 0.86, -0.42), (0.04, 0.86, -0.42), 0.035, 0.035, '#8a6a3a', n=6)
    ring.parent = head
    tail = empty(name + '_tailpiv', (0, -1.1, 1.28), parent=body)
    cyl(name + '_tail', (0, 0, 0), (0, -0.12, -0.72), 0.045, 0.03, G_BUF, n=4, parent=tail)
    ico(name + '_tuft', (0, -0.13, -0.8), 0.07, '#2f2c2a', 1, (0.8, 0.8, 1.4), parent=tail)
    legs = {}
    for k, (lx, ly) in CB_LEGS.items():
        hip = empty(f'{name}_hip{k}', (lx, ly, CB_U + CB_L), parent=body)
        cyl(f'{name}_thigh{k}', (0, 0, 0.12), (0, 0, -CB_U), 0.15, 0.1, G_BUF, n=6, parent=hip)
        knee = empty(f'{name}_knee{k}', (0, 0, -CB_U), parent=hip)
        cyl(f'{name}_shin{k}', (0, 0, 0), (0, 0, -CB_L + 0.06), 0.1, 0.08, MUDC, n=6, parent=knee)
        ico(f'{name}_hoof{k}', (0, 0.03, -CB_L + 0.04), 0.075, '#2b2623', 1, (1.0, 1.3, 0.6), parent=knee)
        legs[k] = (hip, knee)
    return dict(root=root, body=body, head=head, tail=tail, ears=ears, legs=legs, rnd=random.Random(seed))


def _ik2(dy, dz, a, b, bend):
    """two-bone IK in the leg's plane: hip at 0, hoof at (dy forward, dz down negative). Returns (hip angle, knee angle)
    as rotations about local x (positive = the leg swings forward). bend +1 knee forward, -1 knee back"""
    d = math.hypot(dy, dz)
    d = min(d, a + b - 1e-4)
    base = math.atan2(dy, -dz)                         # angle of the hip->hoof line from straight down (forward +)
    cos_h = (a * a + d * d - b * b) / (2 * a * d)
    h = math.acos(max(-1.0, min(1.0, cos_h)))
    cos_k = (a * a + b * b - d * d) / (2 * a * b)
    k = math.pi - math.acos(max(-1.0, min(1.0, cos_k)))
    return base + bend * h, -bend * k


def carabao_walk(C, path, heading_fn=None, stride=1.10, duty=0.68, lift=0.11, puff_events=None, head_life=True):
    """drive C (carabao_model) along path(f) (Vector, ground point under the body centre). Legs from the distance walked
    (a planted hoof stays at its world point through the stance: no slide); head nods 4 deg twice a cycle, hump roll
    1.5 deg; tail swish and ear flicks. Keys on ones. puff_events gets (frame, hoof world point) at each strike."""
    root, body = C['root'], C['body']
    D = [0.0]
    for f in range(1, NK):
        D.append(D[-1] + (path(f) - path(f - 1)).to_2d().length)
    LOC, ROT = [], []
    leg_vals = {k: ([], []) for k in CB_LEGS}
    body_rot, head_rot, tail_rot, ear_rot = [], [], [], []
    r_ = C['rnd']
    ph0 = r_.uniform(0, 6.28)
    prev_down = {k: True for k in CB_LEGS}
    for f in range(NK):
        p = path(f)
        if heading_fn:
            yaw = heading_fn(f)
        else:
            d_ = path(min(NK - 1, f + 2)) - path(max(0, f - 2))
            yaw = math.atan2(d_.y, d_.x) - math.pi / 2 if d_.length > 1e-5 else (ROT[-1][2] if ROT else 0.0)
        LOC.append(tuple(p))
        ROT.append((0.0, 0.0, yaw))
        cyc = D[f] / stride
        t = TQ[min(f, len(TQ) - 1)]
        moving = f > 0 and (D[f] - D[f - 1]) > 1e-5
        for k, (lx, ly) in CB_LEGS.items():
            u = (cyc - CB_PHASE[k]) % 1.0                  # 0 = the hoof lands; stance until duty, swing after
            if u < duty:                                   # stance: the hoof moves back under the body at ground speed
                s_ = u / duty
                fy = stride * duty * (0.5 - s_)
                fz = 0.0
            else:                                          # swing: lifts and reaches forward
                s_ = (u - duty) / (1 - duty)
                e = s_ * s_ * (3 - 2 * s_)
                fy = stride * duty * (-0.5 + e)
                fz = lift * math.sin(math.pi * s_)
            down = u < duty
            if puff_events is not None and down and not prev_down[k] and moving:
                Rz = Matrix.Rotation(yaw, 3, 'Z')
                puff_events.append((f, p + Rz @ Vector((lx, ly + fy, 0.02))))
            prev_down[k] = down
            dz = -(CB_U + CB_L) + fz + 0.06
            bend = 1 if k[1] == 'F' else -1               # the foreleg's knee folds back (hoof under), the hock forward
            hipa, kneea = _ik2(fy, dz, CB_U, CB_L, bend)
            leg_vals[k][0].append(hipa)
            leg_vals[k][1].append(kneea)
        w = 2 * math.pi * cyc
        roll = math.radians(1.5) * math.sin(w) if True else 0.0
        body_rot.append((0.0, roll, 0.0))
        nod = math.radians(4.0) * math.sin(2 * w + 0.5)
        hl = 0.0
        if head_life:
            hl = 0.06 * math.sin(2 * math.pi * t / 5.3 + ph0)
        head_rot.append((-0.05 + nod, 0.0, hl))
        flick = max(0.0, math.sin(2 * math.pi * t / 3.1 + ph0)) ** 8
        tail_rot.append((0.25 * flick + 0.05 * math.sin(w), 0.5 * flick * math.sin(2 * math.pi * t * 1.6) + 0.08 * math.sin(w + 1.0), 0.0))
        ear_rot.append([(0.0, 0.0, (0.6 if j else -0.6) * max(0.0, math.sin(2 * math.pi * t / 2.7 + ph0 + j * 1.3)) ** 10) for j in range(2)])
    k_bake_obj(root, LOC, 'location')
    k_bake_obj(root, ROT, 'rotation_euler')
    k_bake_obj(body, body_rot, 'rotation_euler')
    k_bake_obj(C['head'], head_rot, 'rotation_euler')
    k_bake_obj(C['tail'], tail_rot, 'rotation_euler')
    for j, e in enumerate(C['ears']):
        k_bake_obj(e, [er[j] for er in ear_rot], 'rotation_euler')
    for k, (hip, knee) in C['legs'].items():
        k_bake(hip, 'rotation_euler', 0, leg_vals[k][0])
        k_bake(knee, 'rotation_euler', 0, leg_vals[k][1])
    return D


def carabao_idle(C, loc, yaw, lying=False):
    """a tethered carabao standing (or lying: legs folded under, body lowered) with its head, ears and tail alive"""
    root = C['root']
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    if lying:
        C['body'].location = (0, 0, -0.55)
        for k, (hip, knee) in C['legs'].items():
            hip.rotation_euler = (math.radians(-80 if k[1] == 'F' else 70), 0, 0)
            knee.rotation_euler = (math.radians(150 if k[1] == 'F' else -150), 0, 0)
    r_ = C['rnd']
    ph = r_.uniform(0, 6.28)
    hr, tr, er = [], [], []
    for f in range(0, NK, 2):
        t = TQ[min(f, len(TQ) - 1)]
        graze = max(0.0, math.sin(2 * math.pi * t / 8.5 + ph)) ** 2 * (0.0 if lying else 1.0)
        hr.append((-0.12 - 0.35 * graze + 0.04 * math.sin(2 * math.pi * t / 2.3 + ph), 0.0, 0.2 * math.sin(2 * math.pi * t / 9.0 + ph * 2)))
        flick = max(0.0, math.sin(2 * math.pi * t / 3.4 + ph)) ** 8
        tr.append((0.25 * flick, 0.7 * flick * math.sin(2 * math.pi * t * 1.6), 0.0))
        er.append([(0.0, 0.0, (0.6 if j else -0.6) * max(0.0, math.sin(2 * math.pi * t / 2.7 + ph + j * 1.3)) ** 10) for j in range(2)])
    KF2 = list(range(0, NK, 2))
    for i in range(3):
        fkeys(C['head'], 'rotation_euler', i, [v[i] for v in hr], frames=KF2)
        fkeys(C['tail'], 'rotation_euler', i, [v[i] for v in tr], frames=KF2)
    for j, e in enumerate(C['ears']):
        fkeys(e, 'rotation_euler', 2, [v[j][2] for v in er], frames=KF2)


# ================================================================================================= the cart
WOOD_C, WOOD_DK, IRON_C, BAMBOO_C, CORD = '#7a5e42', '#5a4430', '#3a3634', '#c2a468', '#b8a27a'
SACK_C = ['#cdbb94', '#c2ae86', '#d6c6a0']


def cart3d(name, load=True, hood=False, seed=0, spokes=False):
    """the bamboo-bed carabao cart (local +y forward, the axle at the origin's y, ground z 0): two solid plank wheels
    1.25 m with iron tyres (on their own pivots: spin), bed 2.4 x 1.3, slatted sides 0.5, two shafts 2.6 m forward to a
    neck yoke. Load to 1.9 m: sacks, flat baskets, rolled mats, pots, a chest, a hen coop (hens), two sawali panels and a
    thatch section lashed upright at the back, a pig in a bamboo cage. Returns dict(root, body, wheels, hens, pig_ear)."""
    r_ = random.Random(seed)
    root = empty(name, (0, 0, 0))
    body = empty(name + '_body', (0, 0, 0), parent=root)
    R = 0.625
    mb = KB()
    zb = R + 0.05                                        # the bed's underside
    # the bed: two side rails running forward into the shafts, cross bearers, a bamboo-pole deck
    for sx in (-1, 1):
        mb.beam((sx * 0.6, -1.3, zb), (sx * 0.6, 1.1, zb), 0.1, 0.1, WOOD_C)
        mb.beam((sx * 0.6, 1.1, zb), (sx * 0.18, 3.7, R + 0.38), 0.08, 0.08, WOOD_C)     # the shafts to the yoke
    for k in range(5):
        y = -1.25 + k * 0.58
        mb.beam((-0.68, y, zb + 0.06), (0.68, y, zb + 0.06), 0.06, 0.06, WOOD_DK)
    for k in range(14):
        x = -0.62 + k * 0.095
        mb.cyl((x, -1.3, zb + 0.12), (x, 1.1, zb + 0.12), 0.042, 0.042, BAMBOO_C if k % 3 else '#b39458', n=5)
    # slatted bamboo sides and tail
    for sx in (-1, 1):
        for k in range(7):
            y = -1.25 + k * 0.38
            mb.cyl((sx * 0.66, y, zb + 0.12), (sx * 0.66, y, zb + 0.62), 0.025, 0.025, BAMBOO_C, n=4)
        for z in (0.32, 0.6):
            mb.cyl((sx * 0.66, -1.3, zb + z), (sx * 0.66, 1.1, zb + z), 0.028, 0.028, BAMBOO_C, n=4)
    # the yoke over the hump (at the shafts' tips) with its two pegs
    mb.beam((-0.45, 3.7, R + 0.48), (0.45, 3.7, R + 0.48), 0.1, 0.12, WOOD_DK)
    for sx in (-1, 1):
        mb.cyl((sx * 0.3, 3.7, R + 0.2), (sx * 0.3, 3.7, R + 0.72), 0.03, 0.03, WOOD_DK, n=5)
    # the axle
    mb.cyl((-0.85, 0, R), (0.85, 0, R), 0.05, 0.05, WOOD_DK, n=6)
    hens, pig_ear = [], None
    if load and not hood:
        zl = zb + 0.16
        for k in range(5):                                   # sacks of palay
            x, y = r_.uniform(-0.35, 0.35), -0.9 + k * 0.42
            mb.ico((x, y, zl + 0.2 + (0.3 if k in (1, 3) else 0.0)), 0.25, r_.choice(SACK_C), sq=(1.2, 0.85, 0.75), seed=seed * 10 + k, jit=0.1)
        for k, (x, y, z) in enumerate(((-0.3, 0.55, 0.7), (0.25, -0.3, 0.95))):   # flat baskets of rice (bilao)
            mb.cyl((x, y, zl + z), (x, y, zl + z + 0.07), 0.34, 0.36, '#b89a62', n=12)
            mb.cyl((x, y, zl + z + 0.07), (x, y, zl + z + 0.09), 0.3, 0.26, '#ece4d0', n=12)
        for k in range(3):                                   # rolled sleeping mats
            y = -1.0 + k * 0.25
            mb.cyl((-0.62, y, zl + 1.05 + 0.1 * k), (0.62, y, zl + 1.05 + 0.1 * k), 0.11, 0.11, r_.choice(('#c9ad78', '#b89a62', '#d1b986')), n=8)
        for k in range(4):                                   # clay pots
            x, y = (-0.45 + 0.3 * k), 0.95
            mb.lathe((x, y, zl), [(0.0, 0.0), (0.12, 0.02), (0.17, 0.12), (0.15, 0.24), (0.09, 0.3), (0.1, 0.33)], '#9a5a3a' if k % 2 else '#a8683f', n=9, cap_bot=True)
        mb.box(0.05, -0.15, zl + 0.45, 0.55, 0.35, zl + 0.85, '#6a4a30')       # a wooden chest
        mb.box(0.03, -0.17, zl + 0.83, 0.57, 0.37, zl + 0.87, '#5a3e28')
        # the hen coop (bamboo cage) with three hens (their heads bob)
        cx, cy, cz = -0.25, 0.1, zl + 1.28
        for k in range(8):
            a = 2 * math.pi * k / 8
            mb.cyl((cx + 0.28 * math.cos(a), cy + 0.22 * math.sin(a), cz), (cx + 0.28 * math.cos(a), cy + 0.22 * math.sin(a), cz + 0.36), 0.012, 0.012, BAMBOO_C, n=4)
        mb.cyl((cx, cy, cz), (cx, cy, cz + 0.02), 0.3, 0.3, BAMBOO_C, n=10)
        mb.cyl((cx, cy, cz + 0.36), (cx, cy, cz + 0.38), 0.3, 0.25, BAMBOO_C, n=10)
        # the house's walls: two sawali panels and a thatch section lashed upright at the back
        for k, sx in enumerate((-0.35, 0.3)):
            mb.obox((sx, -1.22, zl + 0.95), (0.32, 0.03, 0.82), (8 - 16 * k, 0, 0), '#a88d5e')
            for j in range(6):
                mb.obox((sx, -1.255, zl + 0.3 + 0.26 * j), (0.32, 0.006, 0.05), (8 - 16 * k, 0, 0), '#8f774c')
        mb.obox((0.0, -1.36, zl + 1.25), (0.62, 0.06, 0.5), (-6, 0, 0), '#b49a62')
        for j in range(5):
            mb.obox((0.0, -1.42, zl + 0.85 + 0.18 * j), (0.64, 0.03, 0.06), (-6, 0, 0), '#a88f58')
        # cords
        for y in (-0.7, 0.0, 0.6):
            mb.cyl((-0.66, y, zl + 0.5), (0.0, y + 0.05, zl + 1.6), 0.009, 0.009, CORD, n=4)
            mb.cyl((0.0, y + 0.05, zl + 1.6), (0.66, y, zl + 0.5), 0.009, 0.009, CORD, n=4)
        mb.cyl((-0.66, -1.2, zl + 0.6), (0.66, -1.2, zl + 1.5), 0.009, 0.009, CORD, n=4)
        mb.cyl((0.66, -1.2, zl + 0.6), (-0.66, -1.2, zl + 1.5), 0.009, 0.009, CORD, n=4)
        # the pig cage (on the deck at the front right) and the pig
        px, py, pz = 0.38, 0.55, zl + 0.02
        for k in range(6):
            mb.cyl((px - 0.22, py - 0.4 + k * 0.16, pz), (px - 0.22, py - 0.4 + k * 0.16, pz + 0.34), 0.012, 0.012, BAMBOO_C, n=4)
            mb.cyl((px + 0.22, py - 0.4 + k * 0.16, pz), (px + 0.22, py - 0.4 + k * 0.16, pz + 0.34), 0.012, 0.012, BAMBOO_C, n=4)
        mb.ico((px, py, pz + 0.16), 0.2, '#3a3433', sq=(0.85, 1.6, 0.75), seed=seed + 3)
        mb.ico((px, py + 0.32, pz + 0.18), 0.11, '#3a3433', sq=(0.9, 1.0, 0.8), seed=seed + 4)
    if hood:                                                 # the arched woven-mat hood
        n_ = 9
        for i in range(n_ + 1):
            a = math.pi * i / n_
            for j in range(5):
                y0, y1 = -1.3 + j * 0.48, -1.3 + (j + 1) * 0.48
                if i < n_:
                    a1 = math.pi * (i + 1) / n_
                    p = [(0.7 * math.cos(a), y0, zb + 0.6 + 0.85 * math.sin(a)), (0.7 * math.cos(a1), y0, zb + 0.6 + 0.85 * math.sin(a1)),
                         (0.7 * math.cos(a1), y1, zb + 0.6 + 0.85 * math.sin(a1)), (0.7 * math.cos(a), y1, zb + 0.6 + 0.85 * math.sin(a))]
                    mb.poly(p, [(0, 1, 2, 3), (3, 2, 1, 0)], '#b89a62' if (i + j) % 2 else '#a88a55')
        for j in range(6):
            y = -1.3 + j * 0.48
            for i in range(n_):
                a, a1 = math.pi * i / n_, math.pi * (i + 1) / n_
                mb.cyl((0.71 * math.cos(a), y, zb + 0.6 + 0.86 * math.sin(a)), (0.71 * math.cos(a1), y, zb + 0.6 + 0.86 * math.sin(a1)), 0.015, 0.015, BAMBOO_C, n=4)
        for k in range(3):
            mb.ico((r_.uniform(-0.3, 0.3), -0.5 + k * 0.6, zb + 0.4), 0.25, r_.choice(SACK_C), sq=(1.2, 0.85, 0.75), seed=seed * 10 + k, jit=0.1)
    ob = mb.build(name + '_bed', parent=body)
    if load and not hood:
        for k in range(3):                                   # hens: a body and a bobbing head each
            hx, hy = -0.25 + (k - 1) * 0.14, 0.1 + (k % 2) * 0.08 - 0.04
            hb = KB()
            hb.ico((0, 0, 0.0), 0.09, r_.choice(('#a8562e', '#e8e0d0', '#3a302a')), sq=(0.8, 1.2, 0.9), seed=seed + 20 + k)
            hb.cyl((0, -0.08, 0.02), (0, -0.16, 0.1), 0.03, 0.01, '#3a302a', n=4)
            hob = hb.build(f'{name}_hen{k}', parent=body)
            hob.location = (hx, hy, zb + 0.16 + 1.28 + 0.1)
            hh = KB()
            hh.ico((0, 0, 0), 0.04, '#c0402a', sq=(0.8, 1.1, 1.0), seed=seed + 30 + k)
            hh.cyl((0, 0.04, 0.0), (0, 0.075, -0.01), 0.012, 0.0, '#d8b04a', n=4)
            hhd = hh.build(f'{name}_henhead{k}', parent=hob)
            hhd.location = (0, 0.09, 0.08)
            hens.append(hhd)
        pe = KB()
        pe.ico((0, 0, 0), 0.05, '#3a3433', sq=(1.2, 0.4, 1.0), seed=seed + 40)
        pig_ear = pe.build(name + '_pigear', parent=body)
        pig_ear.location = (0.38 + 0.08, 0.55 + 0.38, zb + 0.16 + 0.3)
    wheels = []
    for sx in (-1, 1):
        wp = empty(f'{name}_wheel{sx}', (sx * 0.8, 0.0, R), parent=root)
        wb = KB()
        n_ = 18
        if spokes:                                           # r2 (Z3): a spoked wheel, hub, felloe and a pale worn tyre that takes the firelight
            for i in range(n_):
                a0_, a1_ = 2 * math.pi * i / n_, 2 * math.pi * (i + 1) / n_
                for r0_, r1_, col_ in ((R, R * 0.9, '#9a948c'), (R * 0.9, R * 0.8, WOOD_C)):
                    for xx in (-0.05, 0.05):
                        wb.poly([(xx, r0_ * math.cos(a0_), r0_ * math.sin(a0_)), (xx, r0_ * math.cos(a1_), r0_ * math.sin(a1_)),
                                 (xx, r1_ * math.cos(a1_), r1_ * math.sin(a1_)), (xx, r1_ * math.cos(a0_), r1_ * math.sin(a0_))], [(0, 1, 2, 3), (3, 2, 1, 0)], col_)
                wb.poly([(-0.05, R * math.cos(a0_), R * math.sin(a0_)), (0.05, R * math.cos(a0_), R * math.sin(a0_)),
                         (0.05, R * math.cos(a1_), R * math.sin(a1_)), (-0.05, R * math.cos(a1_), R * math.sin(a1_))], [(0, 1, 2, 3), (3, 2, 1, 0)], '#b0aaa0')
            for i in range(12):
                a_ = 2 * math.pi * i / 12
                wb.cyl((0, 0.12 * math.cos(a_), 0.12 * math.sin(a_)), (0, R * 0.82 * math.cos(a_), R * 0.82 * math.sin(a_)), 0.025, 0.02, WOOD_DK, n=4)
            wb.cyl((-0.14, 0, 0), (0.14, 0, 0), 0.13, 0.13, WOOD_DK, n=8)
        else:
            for i in range(n_):                                  # the tyre
                a0, a1 = 2 * math.pi * i / n_, 2 * math.pi * (i + 1) / n_
                wb.poly([(-0.05, R * math.cos(a0), R * math.sin(a0)), (0.05, R * math.cos(a0), R * math.sin(a0)),
                         (0.05, R * math.cos(a1), R * math.sin(a1)), (-0.05, R * math.cos(a1), R * math.sin(a1))], [(0, 1, 2, 3), (3, 2, 1, 0)], IRON_C)
            for j, (y0, y1) in enumerate(((-R * 0.97, -R * 0.33), (-R * 0.33, R * 0.33), (R * 0.33, R * 0.97))):   # three planks
                for i in range(10):
                    z0 = -R * 0.97 + (2 * R * 0.97) * i / 10
                    z1 = z0 + (2 * R * 0.97) / 10
                    ok = lambda y, z: y * y + z * z <= (R * 0.97) ** 2 + 1e-6
                    ys = [max(y0, -math.sqrt(max(0.0, (R * 0.97) ** 2 - z * z))) for z in (z0, z1)]
                    ye = [min(y1, math.sqrt(max(0.0, (R * 0.97) ** 2 - z * z))) for z in (z0, z1)]
                    if ys[0] >= ye[0] and ys[1] >= ye[1]:
                        continue
                    wb.poly([(-0.045, ys[0], z0), (-0.045, ye[0], z0), (-0.045, ye[1], z1), (-0.045, ys[1], z1)], [(0, 1, 2, 3), (3, 2, 1, 0)], (WOOD_C, '#6a5038', '#84664a')[j])
                    wb.poly([(0.045, ys[0], z0), (0.045, ye[0], z0), (0.045, ye[1], z1), (0.045, ys[1], z1)], [(0, 1, 2, 3), (3, 2, 1, 0)], (WOOD_C, '#6a5038', '#84664a')[j])
            wb.cyl((-0.12, 0, 0), (0.12, 0, 0), 0.13, 0.13, WOOD_DK, n=8)
            wb.beam((0.05, -R * 0.8, -0.2), (0.05, R * 0.8, -0.2), 0.03, 0.06, WOOD_DK)   # cleats across the planks
            wb.beam((0.05, -R * 0.8, 0.2), (0.05, R * 0.8, 0.2), 0.03, 0.06, WOOD_DK)
        wo = wb.build(f'{name}_wheelmesh{sx}', parent=wp)
        wheels.append(wp)
    return dict(root=root, body=body, wheels=wheels, hens=hens, pig_ear=pig_ear, R=R)


def cart_drive(Cc, path, yaw_fn=None, wobble=1.5, seed=0):
    """the cart along path(f) (the axle centre on the ground): wheel rotation locked to the distance travelled
    (angle = distance / R), a 1.5 deg wheel wobble, the load swaying 1 deg with it, hens' heads bobbing, the pig's ear"""
    r_ = random.Random(seed)
    D = [0.0]
    for f in range(1, NK):
        D.append(D[-1] + (path(f) - path(f - 1)).to_2d().length)
    LOC, ROT, WR, BR = [], [], [], []
    for f in range(NK):
        p = path(f)
        if yaw_fn:
            yaw = yaw_fn(f)
        else:
            d_ = path(min(NK - 1, f + 2)) - path(max(0, f - 2))
            yaw = math.atan2(d_.y, d_.x) - math.pi / 2 if d_.length > 1e-5 else (ROT[-1][2] if ROT else 0.0)
        LOC.append(tuple(p))
        ROT.append((0.0, 0.0, yaw))
        a = D[f] / Cc['R']
        WR.append(a)
        wob = math.radians(wobble) * math.sin(a * 1.0 + seed)
        BR.append((math.radians(0.4) * math.sin(a * 2.0), math.radians(1.0) * math.sin(a + seed), 0.0))
    k_bake_obj(Cc['root'], LOC, 'location')
    k_bake_obj(Cc['root'], ROT, 'rotation_euler')
    for j, w in enumerate(Cc['wheels']):
        k_bake_obj(w, [(-WR[f], 0.0, math.radians(wobble) * math.sin(WR[f] + j * 2.1 + seed) * 0.7) for f in range(NK)], 'rotation_euler')
    k_bake_obj(Cc['body'], BR, 'rotation_euler')
    KF2 = list(range(0, NK, 2))
    for k, h in enumerate(Cc['hens']):
        ph = r_.uniform(0, 6.28)
        fkeys(h, 'rotation_euler', 0, [0.35 * max(0.0, math.sin(2 * math.pi * TQ[min(f, len(TQ) - 1)] / (1.1 + 0.3 * k) + ph)) ** 3 for f in KF2], frames=KF2)
        fkeys(h, 'rotation_euler', 2, [0.5 * math.sin(2 * math.pi * TQ[min(f, len(TQ) - 1)] / (2.3 + 0.4 * k) + ph) for f in KF2], frames=KF2)
    if Cc['pig_ear']:
        fkeys(Cc['pig_ear'], 'rotation_euler', 1, [0.5 * max(0.0, math.sin(2 * math.pi * TQ[min(f, len(TQ) - 1)] / 2.9)) ** 12 for f in KF2], frames=KF2)
    return D


# ================================================================================================= shelters
def leanto(mb, c, yaw, w=2.6, d=2.0, h=1.9, seed=0, mat_wall=None, roof=None):
    """a lean-to: four bamboo poles (the front pair taller), one sloped roof of nipa or a woven mat, a mat wall on one side"""
    r_ = random.Random(seed)
    Rm = Matrix.Rotation(yaw, 3, 'Z')
    T = lambda x, y, z: tuple(Vector(c) + Rm @ Vector((x, y, z)))
    hb = h * r_.uniform(0.45, 0.6)
    for sx in (-1, 1):
        mb.cyl(T(sx * w / 2, -d / 2, 0), T(sx * w / 2, -d / 2, h), 0.04, 0.035, BAMBOO_C, n=5)
        mb.cyl(T(sx * w / 2, d / 2, 0), T(sx * w / 2, d / 2, hb), 0.04, 0.035, BAMBOO_C, n=5)
    roof = roof or r_.choice(('#b49a62', '#a88f58', '#c2a96f', '#b8a070', '#9a8358'))
    pit = r_.uniform(-0.08, 0.08)
    mb.poly([T(-w / 2 - 0.2, -d / 2 - 0.25, h + 0.05), T(w / 2 + 0.2, -d / 2 - 0.25, h + 0.05 + pit),
             T(w / 2 + 0.2, d / 2 + 0.2, hb - 0.05 + pit), T(-w / 2 - 0.2, d / 2 + 0.2, hb - 0.05)], [(0, 1, 2, 3), (3, 2, 1, 0)], roof)
    for j in range(r_.randint(1, 3)):                        # patches
        u, v = r_.uniform(-0.6, 0.4), r_.uniform(-0.4, 0.3)
        zz = h + (hb - h) * (v / d + 0.5) + 0.03
        mb.poly([T(u * w / 2, v, zz), T(u * w / 2 + 0.6, v, zz), T(u * w / 2 + 0.6, v + 0.5, zz - 0.2), T(u * w / 2, v + 0.5, zz - 0.2)],
                [(0, 1, 2, 3)], r_.choice(('#8f7a50', '#c8b080', '#7d6a48')))
    if r_.random() < 0.7:                                     # a mat wall on one side
        sx = r_.choice((-1, 1))
        mb.poly([T(sx * w / 2, -d / 2, 0.02), T(sx * w / 2, d / 2, 0.02), T(sx * w / 2, d / 2, hb), T(sx * w / 2, -d / 2, h)], [(0, 1, 2, 3), (3, 2, 1, 0)],
                mat_wall or r_.choice(('#a88d5e', '#9a8158', '#b39a6a')))
    if r_.random() < 0.6:                                     # a back wall
        mb.poly([T(-w / 2, d / 2, 0.02), T(w / 2, d / 2, 0.02), T(w / 2, d / 2, hb), T(-w / 2, d / 2, hb)], [(0, 1, 2, 3), (3, 2, 1, 0)],
                r_.choice(('#a88d5e', '#9a8158', '#8f7a50')))


def sibley(mb, c, base=5.5, apex=3.7, seed=0, door_yaw=math.pi, flat=False):
    """the Sibley tent: a true cone (no wall), 16 flat gores alternating +/-4 % value with a seam ridge on each, an iron
    cap ring with the pole end, the door flap pinned open on one side (dark inside), 16 pegs with loops, a mud splash and
    a damp band 0.3 m up the skirt, two patches, a sag between pegs. flat=True: the burned, flattened canvas"""
    r_ = random.Random(seed)
    cx, cy = c
    R = base / 2
    n = 16
    C0, C1 = '#e6dcc4', '#ddd2b9'
    if flat:
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            h0, h1 = r_.uniform(0.15, 0.4), r_.uniform(0.15, 0.4)
            rr0, rr1 = R * r_.uniform(0.85, 1.1), R * r_.uniform(0.85, 1.1)
            col = r_.choice(('#b9b2a2', '#a8a092', '#8a857c', '#6e6a64'))
            mb.poly([(cx, cy, r_.uniform(0.2, 0.35)), (cx + rr0 * math.cos(a0), cy + rr0 * math.sin(a0), 0.03),
                     (cx + rr1 * math.cos(a1), cy + rr1 * math.sin(a1), 0.03)], [(0, 1, 2)], col)
            mid = ((a0 + a1) / 2)
            mb.poly([(cx + 0.55 * R * math.cos(a0), cy + 0.55 * R * math.sin(a0), h0), (cx + 0.55 * R * math.cos(a1), cy + 0.55 * R * math.sin(a1), h1),
                     (cx + 0.8 * R * math.cos(mid), cy + 0.8 * R * math.sin(mid), 0.08)], [(0, 1, 2), (2, 1, 0)], '#4a4642')
        mb.cyl((cx - 1.2, cy, 0.12), (cx + 1.6, cy + 0.4, 0.1), 0.05, 0.05, '#2b2724', n=5)       # the fallen pole, charred
        return
    door = door_yaw
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        dd = (am - door + math.pi) % (2 * math.pi) - math.pi
        col = C0 if i % 2 else C1
        sag = 0.06
        # each gore: apex -> skirt, the skirt edge sagging between pegs (a mid vertex pulled in)
        pa = (cx, cy, apex - 0.15)
        p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0), 0.02)
        p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1), 0.02)
        pm = (cx + (R - sag) * math.cos(am), cy + (R - sag) * math.sin(am), 0.12)
        if abs(dd) < 0.2:                                    # the door: a dark opening 1.0 m wide, the flap folded back
            q0 = (cx + R * 0.95 * math.cos(a0), cy + R * 0.95 * math.sin(a0), 0.0)
            mb.poly([pa, (cx + 0.55 * R * math.cos(a0), cy + 0.55 * R * math.sin(a0), apex * 0.45), q0], [(0, 1, 2)], col)
            mb.poly([(cx + 0.3 * R * math.cos(am), cy + 0.3 * R * math.sin(am), apex * 0.7), p0, p1], [(0, 1, 2)], '#2a2520')
            fl = (cx + (R + 0.35) * math.cos(a1 + 0.12), cy + (R + 0.35) * math.sin(a1 + 0.12), 0.05)
            mb.poly([(cx + 0.45 * R * math.cos(a1), cy + 0.45 * R * math.sin(a1), apex * 0.5), p1, fl], [(0, 1, 2), (2, 1, 0)], C1)
            continue
        mb.poly([pa, p0, pm], [(0, 1, 2)], col)
        mb.poly([pa, pm, p1], [(0, 1, 2)], col)
        # the damp band and mud splash on the skirt
        z0b = 0.02
        for t0, t1, cc in ((0.0, 0.08, '#b8ad96'), (0.0, 0.03, '#8f8370')):
            q0 = Vector(p0).lerp(Vector(pa), t0)
            q1 = Vector(p1).lerp(Vector(pa), t0)
            q2 = Vector(p1).lerp(Vector(pa), t1)
            q3 = Vector(p0).lerp(Vector(pa), t1)
            nrm = Vector((math.cos(am), math.sin(am), 0.0)) * 0.006
            mb.poly([q0 + nrm, q1 + nrm, q2 + nrm, q3 + nrm], [(0, 1, 2, 3)], cc)
        # the seam ridge
        sv = Vector(p0)
        mb.cyl(Vector(pa) + Vector((0, 0, -0.05)), sv + Vector((0, 0, 0.02)), 0.012, 0.012, '#cfc4aa', n=3)
        # the peg and its loop
        pg = Vector((cx + (R + 0.18) * math.cos(a0), cy + (R + 0.18) * math.sin(a0), 0.0))
        mb.cyl(pg, pg + Vector((0, 0, 0.18)), 0.02, 0.015, '#6a5038', n=4)
        mb.cyl(Vector(p0) + Vector((0, 0, 0.05)), pg + Vector((0, 0, 0.12)), 0.006, 0.006, CORD, n=3)
    for k in range(2):                                       # two patches
        a = door + math.pi * (0.6 + 0.7 * k)
        t0 = 0.3 + 0.2 * k
        cpt = Vector((cx + R * (1 - t0) * math.cos(a), cy + R * (1 - t0) * math.sin(a), apex * t0 * 0.95))
        nrm = Vector((math.cos(a), math.sin(a), R / apex * 0.6)).normalized()
        tg = Vector((-math.sin(a), math.cos(a), 0))
        up = nrm.cross(tg)
        s_ = 0.22
        mb.poly([cpt + nrm * 0.01 + tg * s_ + up * s_, cpt + nrm * 0.01 - tg * s_ + up * s_, cpt + nrm * 0.01 - tg * s_ - up * s_,
                 cpt + nrm * 0.01 + tg * s_ - up * s_], [(0, 1, 2, 3)], '#cdbf9f')
    # the iron cap ring and the pole end
    mb.cyl((cx, cy, apex - 0.3), (cx, cy, apex - 0.1), 0.18, 0.15, '#4a4644', n=10)
    mb.cyl((cx, cy, apex - 0.12), (cx, cy, apex + 0.12), 0.04, 0.035, '#6a5440', n=6)
