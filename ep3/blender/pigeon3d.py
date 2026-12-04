# Ep 3: a low-poly 3D rock pigeon, rigged, with procedural behaviours (perched idle, take-off, flight, wheeling).
# Replaces the c_pigeon cards in the Balangiga cold open (round 3). Model sheet: Flow sprite_pigeon_PE.jpg (side, front,
# back). Flat-shaded facets, the series' matte materials. About 290 faces; 32 cm beak to tail, 65 cm span.
#
# As a library (balangiga.py):
#   PGN = {'__name__': 'pigeon3d'}; exec(open('pigeon3d.py').read(), PGN)
#   kit = PGN['Kit'](scene, mat_fn)                      # shared mesh + armature data (built once)
#   b = PGN['Pigeon']('p1', seed=3, perch=(x, y, z), yaw=deg, takeoff=f, path=fn(u)->Vector, dur=s)   or wheel=dict(...)
#   kit.bake(b, nframes, fps)                            # one armature object + one linked mesh per bird, every frame keyed
# Studio test (turntable of poses):  blender -b --python ep3/blender/pigeon3d.py -- <outdir>
#
# Bones (all rest-aligned with the bird: +Y forward, +Z up, +X the bird's right): body (root), neck, head, tail (fans by
# x scale), arm.R/hand.R and arm.L/hand.L (shoulder and wrist: the wing flaps, sweeps and folds), leg.R/leg.L (tuck).
# Timing decision (round 3): flaps, take-off and flight paths are smooth on ones (24 fps) with motion blur: 6-8 beats/s
# on twos is under 2 samples a beat and strobes; perched idle (head turns, bobs, shuffles) is stepped on twos, which is
# both the series' life rhythm and how a pigeon's head really moves (holds and snaps).
import bpy, math, random, zlib
from mathutils import Vector, Matrix, Quaternion

S = 0.93                                                       # overall scale (the loft is drawn ~0.35 m beak to tail)
PERCH_PITCH = 40.0                                             # perched body pitch (deg, nose up)
WX = 1.075                                                     # wings drawn a touch long: 65 cm span after S

COL = dict(body='#7c89a5', head='#5d6679', green='#6b8c74', purple='#87618a', wing='#8a97b2', wing2='#7884a0',
           bar='#2f2e3b', tip='#3e3f4c', under='#c4c9d3', tail='#717e98', band='#2f2e3b', feet='#c26868',
           beak='#2f3037', cere='#e6e1d6', eye='#d47a2c', pupil='#1d1b1f', chest='#8592ad')


def _rx(a):
    return Quaternion((1, 0, 0), a)


def _ry(a):
    return Quaternion((0, 1, 0), a)


def _rz(a):
    return Quaternion((0, 0, 1), a)


def _mirror(q):
    """a +X-side bone rotation mirrored onto the -X side"""
    return Quaternion((q.w, q.x, -q.y, -q.z))


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))) if b != a else float(x >= a)
    return t * t * (3 - 2 * t)


BONES = {                                                       # name: (head, parent)
    'body': ((0, 0, 0), None),
    'neck': ((0, 0.066, 0.018), 'body'),
    'head': ((0, 0.100, 0.048), 'neck'),
    'tail': ((0, -0.086, 0.011), 'body'),
    'arm.R': ((0.05, 0.03, 0.031), 'body'), 'hand.R': ((0.15 * WX, 0.035, 0.034), 'arm.R'),
    'arm.L': ((-0.05, 0.03, 0.031), 'body'), 'hand.L': ((-0.15 * WX, 0.035, 0.034), 'arm.L'),
    'leg.R': ((0.014, 0.005, -0.03), 'body'), 'leg.L': ((-0.014, 0.005, -0.03), 'body'),
}


def build_geometry():
    """verts, faces, per-face colour key, per-vert bone (unscaled loft, then S)"""
    V, F, C, B = [], [], [], []

    def add(vs, fs, col, bone):
        n = len(V)
        V.extend(Vector(v) for v in vs)
        B.extend([bone] * len(vs))
        for f in fs:
            F.append(tuple(i + n for i in f))
            C.append(col if isinstance(col, str) else col(f, vs))
    # ---- body, neck, head: a loft of octagons (top at k=0), flight posture (body level)
    rings = [  # y, zc, rx, rz_top, rz_bottom, bone
        (-0.090, 0.012, 0.018, 0.010, 0.008, 'body'), (-0.055, 0.008, 0.036, 0.030, 0.026, 'body'),
        (-0.010, 0.004, 0.048, 0.040, 0.042, 'body'), (0.035, 0.004, 0.047, 0.040, 0.046, 'body'),
        (0.065, 0.016, 0.036, 0.032, 0.036, 'body'), (0.085, 0.032, 0.025, 0.023, 0.025, 'neck'),
        (0.100, 0.048, 0.020, 0.020, 0.020, 'head'), (0.118, 0.058, 0.021, 0.022, 0.019, 'head'),
        (0.136, 0.058, 0.017, 0.018, 0.015, 'head'), (0.148, 0.054, 0.009, 0.010, 0.008, 'head')]
    NR = 8
    base = len(V)
    for y, zc, rx, rt, rb, bone in rings:
        for k in range(NR):
            th = 2 * math.pi * k / NR
            c = math.cos(th)
            V.append(Vector((rx * math.sin(th), y, zc + (rt if c > 0 else rb) * c)))
            B.append(bone)

    def seg_col(i, k):
        top = k in (0, 1, 7)                                    # k = face index round the ring (0 = top right)
        low = k in (3, 4)
        if i <= 2:
            return 'body' if not low else 'chest'
        if i == 3:
            return 'chest' if low or k in (2, 5) else 'body'
        if i in (4, 5):                                         # the neck: two iridescent facets, green above, purple below
            return 'purple' if (low or k in (2, 5)) else 'green'
        return 'head'
    for i in range(len(rings) - 1):
        for k in range(NR):
            a, b_ = base + i * NR + k, base + i * NR + (k + 1) % NR
            F.append((a, b_, b_ + NR, a + NR))
            C.append(seg_col(i, k))
    # caps
    tail_c = len(V)
    V.append(Vector((0, -0.094, 0.012)))
    B.append('body')
    nose_c = len(V)
    V.append(Vector((0, 0.151, 0.054)))
    B.append('head')
    for k in range(NR):
        F.append((base + (k + 1) % NR, base + k, tail_c))
        C.append('body')
        o = base + (len(rings) - 1) * NR
        F.append((o + k, o + (k + 1) % NR, nose_c))
        C.append('head')
    # ---- beak (dark) with the white cere at its base
    bz, by = 0.051, 0.147
    add([(-0.004, by, bz + 0.004), (0.004, by, bz + 0.004), (0.004, by, bz - 0.004), (-0.004, by, bz - 0.004), (0, 0.170, bz - 0.002)],
        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'beak', 'head')
    add([(-0.0045, by - 0.002, bz + 0.0035), (0.0045, by - 0.002, bz + 0.0035), (0, by + 0.009, bz + 0.003), (0, by + 0.001, bz + 0.0085)],
        [(0, 1, 3), (1, 2, 3), (2, 0, 3)], 'cere', 'head')
    # ---- eyes: an orange hexagon with a dark pupil, each side
    for s_ in (1, -1):
        cx, cy, cz = s_ * 0.0205, 0.123, 0.063
        ring = [(cx + s_ * 0.0006, cy + 0.0045 * math.cos(2 * math.pi * k / 6), cz + 0.0045 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
        fs = [(6, k, (k + 1) % 6) if s_ > 0 else (6, (k + 1) % 6, k) for k in range(6)]
        add(ring + [(cx + s_ * 0.0006, cy, cz)], fs, 'eye', 'head')
        pu = [(cx + s_ * 0.0011, cy + 0.0019 * math.cos(2 * math.pi * k / 6), cz + 0.0019 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
        add(pu + [(cx + s_ * 0.0011, cy, cz)], fs, 'pupil', 'head')
    # ---- wings: two sheets (top grey with the two dark bars and dark primary tips; underside pale), back-face culled so
    # each side shows its own colour. Stations from the shoulder out: x, leading y, trailing y, z
    st = [(0.045, 0.050, -0.050, 0.031), (0.090, 0.058, -0.072, 0.033), (0.150, 0.058, -0.082, 0.034),
          (0.215, 0.040, -0.088, 0.032), (0.275, 0.010, -0.075, 0.029), (0.325, -0.030, -0.052, 0.026)]
    bands = [0.0, 0.42, 0.54, 0.64, 0.76, 1.0]
    top_cols = [['wing', 'bar', 'wing', 'bar', 'wing2']] * 2 + [['wing', 'wing', 'wing2', 'wing2', 'tip'], ['wing', 'wing2', 'tip', 'tip', 'tip'],
                                                                 ['wing2', 'tip', 'tip', 'tip', 'tip']]
    for s_ in (1, -1):
        side = 'R' if s_ > 0 else 'L'
        for i in range(len(st) - 1):
            (x0, l0, t0, z0), (x1, l1, t1, z1) = st[i], st[i + 1]
            bone = f'arm.{side}' if i < 2 else f'hand.{side}'
            bone_in = f'arm.{side}' if i < 3 else f'hand.{side}'
            for j in range(len(bands) - 1):
                fa, fb = bands[j], bands[j + 1]
                pin = [(s_ * x0 * WX, l0 + (t0 - l0) * fa, z0), (s_ * x0 * WX, l0 + (t0 - l0) * fb, z0)]
                pout = [(s_ * x1 * WX, l1 + (t1 - l1) * fa, z1), (s_ * x1 * WX, l1 + (t1 - l1) * fb, z1)]
                A, D, B_, C_ = pin[0], pin[1], pout[0], pout[1]
                for sheet, dz, col in (('top', 0.0015, top_cols[i][j]), ('under', -0.0015, 'under')):
                    vs = [(p[0], p[1], p[2] + dz) for p in (A, D, C_, B_)]
                    up = (sheet == 'top') == (s_ > 0)
                    n = len(V)
                    V.extend(Vector(v) for v in vs)
                    B.extend([bone_in, bone_in, bone, bone])
                    F.append((n, n + 1, n + 2, n + 3) if up else (n + 3, n + 2, n + 1, n))
                    C.append(col + ('_c' if True else ''))
    # ---- tail: a flat fan, the dark band at the tip; two culled sheets
    rows = [(-0.080, 0.018), (-0.150, 0.040), (-0.158, 0.041), (-0.176, 0.044)]
    ncol = 4
    for sheet, dz in (('top', 0.0012), ('under', -0.0012)):
        n0 = len(V)
        for y, w in rows:
            for c in range(ncol + 1):
                u = -1 + 2 * c / ncol
                yy = y - (0.006 * (1 - u * u) if y < -0.1 else 0.0)  # the tip a little rounded
                V.append(Vector((u * w, yy, 0.011 + dz - 0.10 * (-0.080 - y) * 0.25)))
                B.append('tail')
        for r in range(len(rows) - 1):
            for c in range(ncol):
                a = n0 + r * (ncol + 1) + c
                q = (a, a + 1, a + ncol + 2, a + ncol + 1)
                F.append(q[::-1] if sheet == 'top' else q)
                col = 'band' if r == 2 else ('tail' if sheet == 'top' else 'under')
                C.append(col + '_c')
    # ---- legs and feet (pink-red)
    for s_ in (1, -1):
        side = 'R' if s_ > 0 else 'L'
        hip, ank = Vector((s_ * 0.014, 0.005, -0.030)), Vector((s_ * 0.016, 0.010, -0.064))
        ring0 = [hip + Vector((0.0045 * math.cos(a), 0.0045 * math.sin(a), 0)) for a in (0, 1.57, 3.14, 4.71)]
        ring1 = [ank + Vector((0.0028 * math.cos(a), 0.0028 * math.sin(a), 0)) for a in (0, 1.57, 3.14, 4.71)]
        add(ring0 + ring1, [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], 'feet', f'leg.{side}')
        toes = []
        for dx, dy in ((-0.010, 0.024), (0.0, 0.028), (0.010, 0.024), (0.0, -0.014)):
            tip = ank + Vector((dx * s_, dy, -0.005))
            sideways = Vector((dy, -dx * s_, 0)).normalized() * 0.0022
            toes += [(ank + sideways + Vector((0, 0, -0.003)))[:], (ank - sideways + Vector((0, 0, -0.003)))[:], tip[:]]
        add(toes, [(3 * t, 3 * t + 1, 3 * t + 2) for t in range(4)], 'feet', f'leg.{side}')
    for i, v in enumerate(V):
        V[i] = v * S
    return V, F, C, B


class Kit:
    """the shared pigeon mesh (materials, vertex groups) and armature data; bakes birds"""

    def __init__(self, scene, mat_fn, coll=None):
        self.sc = scene
        self.coll = coll or scene.collection
        V, F, C, B = build_geometry()
        me = bpy.data.meshes.new('pigeon3d')
        me.from_pydata([v[:] for v in V], [], F)
        keys = []
        for c in C:
            if c not in keys:
                keys.append(c)
        for k in keys:
            me.materials.append(self._mat(k, mat_fn))
        for p, c in zip(me.polygons, C):
            p.material_index = keys.index(c)
            p.use_smooth = False
        me.validate()
        self.mesh = me
        self.vgroups = B
        self.nfaces = len(F)
        arm = bpy.data.armatures.new('pigeon3d_rig')
        tmp = bpy.data.objects.new('_pigeon_rig_build', arm)
        self.coll.objects.link(tmp)
        vl = bpy.context.view_layer
        vl.objects.active = tmp
        bpy.ops.object.mode_set(mode='EDIT')
        for name, (h, par) in BONES.items():
            eb = arm.edit_bones.new(name)
            eb.head = Vector(h) * S
            eb.tail = (Vector(h) + Vector((0, 0.03, 0))) * S
            eb.roll = 0.0
            if par:
                eb.parent = arm.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.data.objects.remove(tmp)
        self.arm = arm
        # the folded wing (+X side): span back, a little down and in; the upper surface out; chord hanging down
        s = Vector((-0.06, -1.0, -0.26)).normalized()
        n0 = Vector((1.0, 0.0, 0.25))
        n = (n0 - s * n0.dot(s)).normalized()
        c = n.cross(s)
        self.q_fold = Matrix((s, c, n)).transposed().to_quaternion()
        hip_body = Vector(BONES['leg.R'][0]) * S
        self.leg_len = (Vector((0.016, 0.010, -0.069)) - Vector((0.014, 0.005, -0.030))).length * S

    def _mat(self, key, mat_fn):
        cull = key.endswith('_c')
        hx = COL[key[:-2] if cull else key]
        if not cull:
            return mat_fn(hx)
        nm = 'pigeon_' + key
        if nm in bpy.data.materials:
            return bpy.data.materials[nm]
        m = mat_fn(hx).copy()
        m.name = nm
        m.use_backface_culling = True
        return m

    # ------------------------------------------------------------------ baking
    def bake(self, bird, nframes, fps, cam_fn=None):
        ob_a = bpy.data.objects.new('pgn_' + bird.name, self.arm)
        self.coll.objects.link(ob_a)
        ob_a.rotation_mode = 'QUATERNION'
        bpy.context.view_layer.update()                          # (the pose exists once the object is evaluated)
        ob_m = bpy.data.objects.new('pgn_' + bird.name + '_mesh', self.mesh)
        self.coll.objects.link(ob_m)
        ob_m.parent = ob_a
        groups = {}
        for i, bn in enumerate(self.vgroups):
            groups.setdefault(bn, []).append(i)
        for bn, idx in groups.items():
            vg = ob_m.vertex_groups.new(name=bn)
            vg.add(idx, 1.0, 'REPLACE')
        md = ob_m.modifiers.new('rig', 'ARMATURE')
        md.object = ob_a
        ob_a.scale = (bird.size,) * 3
        frames = bird.solve(nframes, fps, self)
        ch = {}                                                  # (target, path, index) -> values

        def put(key, vals):
            ch.setdefault(key, []).append(vals)
        for fr in frames:
            for i in range(3):
                put(('o', 'location', i), fr['loc'][i])
            for i in range(4):
                put(('o', 'rotation_quaternion', i), fr['rot'][i])
            for bn, (q, l, s_) in fr['bones'].items():
                for i in range(4):
                    put((bn, 'rotation_quaternion', i), q[i])
                for i in range(3):
                    put((bn, 'location', i), l[i])
                    put((bn, 'scale', i), s_[i])
            put(('o', 'hide_render', 0), 1.0 if fr.get('hide') else 0.0)
        ad = ob_a.animation_data_create()
        act = bpy.data.actions.new('pgn_' + bird.name)
        ad.action = act
        for (tgt, path, idx), vals in ch.items():
            if tgt == 'o' and path == 'hide_render':
                if max(vals) == 0.0:
                    continue
                dp = 'hide_render'
            else:
                dp = path if tgt == 'o' else f'pose.bones["{tgt}"].{path}'
            if max(vals) - min(vals) < 1e-6:                     # constant: set it, no curve
                if tgt == 'o':
                    if path == 'location':
                        ob_a.location[idx] = vals[0]
                    elif path == 'rotation_quaternion':
                        ob_a.rotation_quaternion[idx] = vals[0]
                else:
                    pb = ob_a.pose.bones[tgt]
                    if path != 'rotation_quaternion':
                        getattr(pb, path)[idx] = vals[0]
                    else:
                        pb.rotation_quaternion[idx] = vals[0]
                continue
            fc = act.fcurves.new(dp, index=(idx if dp != 'hide_render' else 0))
            kp = fc.keyframe_points
            kp.add(len(vals))
            co = []
            for f, v in enumerate(vals):
                co += [float(f), float(v)]
            kp.foreach_set('co', co)
            interp = 0 if dp == 'hide_render' else 1           # CONSTANT / LINEAR
            kp.foreach_set('interpolation', [interp] * len(vals))
            fc.update()
        bird.objects = (ob_a, ob_m)
        return ob_a


class Pigeon:
    """one bird's behaviour. Either perched at `perch` (feet point), facing `yaw` (deg, 0 = +Y), taking off at frame
    `takeoff` along path(u) (u 0..1 over `dur` s, path(0) = the perch) and flying on past its end; or wheeling (wheel =
    dict(c=(x, y, z), r, period, phase, climb)); or flying a path from frame `t0` (fly=path, dur)."""

    TK = 7                                                       # take-off frames: crouch, wings up, push

    def __init__(self, name, seed=None, perch=None, yaw=0.0, takeoff=None, path=None, dur=2.5, wheel=None, fly_t0=None,
                 size=None, rate=None, hide_after=None, track=None):
        self.name = name
        self.track = track                                       # round 4: track(frame) -> world point (overrides the path)
        rb = random.Random(zlib.crc32(name.encode()) if seed is None else seed)
        self.rb = rb
        self.perch = Vector(perch) if perch is not None else None
        self.yaw = math.radians(yaw)
        self.takeoff, self.path, self.dur, self.wheel, self.fly_t0 = takeoff, path, dur, wheel, fly_t0
        self.size = size if size is not None else rb.uniform(0.94, 1.05)
        self.rate = rate if rate is not None else rb.uniform(6.2, 7.6)      # wing beats / s
        self.ph0 = rb.random()
        self.hide_after = hide_after
        # glides: windows (t0, t1) in s from launch where the wings hold a shallow V
        self.glides = []
        t = rb.uniform(0.9, 1.4)
        for _ in range(8):
            g = rb.uniform(0.35, 0.7)
            self.glides.append((t, t + g))
            t += g + rb.uniform(0.8, 1.6)
        # perched idle: head turns (held, snapped), bobs, shuffles; all on twos
        self.idle = []
        t = rb.uniform(0.0, 0.6)
        while t < 30:
            kind = rb.choices(('turn', 'bob', 'shuffle'), (5, 2, 1))[0]
            self.idle.append((t, kind, rb.uniform(-1, 1)))
            t += rb.uniform(0.45, 1.3)

    # ---- positions
    def _path_pos(self, tt, fps):
        """position tt s after the push-off (path, eased in; carried on along its end tangent after u = 1)"""
        if self.track is not None:
            return self.track(tt)
        x = tt / self.dur
        if x <= 1.0:
            u = x * x * (1.6 - 0.6 * x) if x > 0 else 0.0
            return self.path(max(0.0, u))
        e = self.path(1.0)
        d = (self.path(1.0) - self.path(0.98)) / 0.02 * 1.4       # du/dx at x=1 is 1.4
        return e + d * (x - 1.0)

    def _wheel_pos(self, t):
        w = self.wheel
        a = w.get('phase', 0.0) + 2 * math.pi * t / w['period'] * w.get('dir', 1)
        c = Vector(w['c'])
        return c + Vector((w['r'] * math.cos(a), w['r'] * math.sin(a) * w.get('sq', 1.0),
                           w.get('bob', 0.6) * math.sin(a * 2 + w.get('phase', 0.0)) + w.get('climb', 0.0) * t))

    def solve(self, nf, fps, kit):
        H = self.stand_height(kit)
        out = []
        # world positions first (to get velocities)
        mode, pos = [], []
        for f in range(nf + 2):
            t = f / fps
            if self.wheel:
                mode.append('fly')
                pos.append(self._wheel_pos(t))
            elif self.fly_t0 is not None:
                mode.append('fly' if f >= self.fly_t0 else 'pre')
                pos.append(self._path_pos(max(0.0, (f - self.fly_t0) / fps), fps))
            elif self.takeoff is None or f < self.takeoff:
                mode.append('perch')
                pos.append(self.perch + Vector((0, 0, H)))
            elif f < self.takeoff + self.TK:
                mode.append('to')
                pos.append(self.perch + Vector((0, 0, H)))
            else:
                mode.append('fly')
                pos.append(self._path_pos((f - self.takeoff - self.TK) / fps, fps) + Vector((0, 0, H)))
        # banks from the lateral acceleration (smoothed)
        bank = [0.0] * len(pos)
        for f in range(1, len(pos) - 1):
            if mode[f] != 'fly':
                continue
            v = (pos[f + 1] - pos[f - 1]) * (fps / 2)
            a = (pos[f + 1] - 2 * pos[f] + pos[f - 1]) * fps * fps
            if v.length < 1e-4:
                continue
            fw = v.normalized()
            rt = fw.cross(Vector((0, 0, 1)))
            if rt.length < 1e-6:
                continue
            rt.normalize()
            bank[f] = max(-1.0, min(1.0, math.atan2(a.dot(rt), 9.81)))
        bank_s = [sum(bank[max(0, f - 3):f + 4]) / len(bank[max(0, f - 3):f + 4]) for f in range(len(bank))]
        qperch = _rz(self.yaw)
        phase = self.ph0
        launch = (self.takeoff + self.TK) if self.takeoff is not None else (self.fly_t0 if self.fly_t0 is not None else -10 ** 6)
        for f in range(nf):
            t = f / fps
            tq = math.floor(t * 12) / 12                          # on twos (the perched life)
            bones = {}
            m = mode[f]
            hide = m == 'pre' or (self.hide_after is not None and f >= self.hide_after)
            if m in ('perch', 'to'):
                yaw_off, hop, head_yaw, bob = self._idle(tq)
                q_obj = _rz(self.yaw + yaw_off)
                loc = pos[f] + Vector((0, 0, hop))
                k = (f - self.takeoff) if m == 'to' else -1
                a = k / self.TK if k >= 0 else 0.0
                crouch = _ss(0.0, 0.45, a) * (1 - _ss(0.6, 1.0, a))
                pitch = math.radians(PERCH_PITCH) - math.radians(24) * _ss(0.0, 0.5, a) + math.radians(14) * _ss(0.6, 1.0, a)
                wing_w = _ss(0.25, 0.85, a)
                bones['body'] = (_rx(pitch), (0, 0, -0.016 * crouch), (1, 1, 1))
                bones['neck'] = (_rx(math.radians(26) * (1 - 0.6 * a)), (0, 0.006 * bob, 0), (1, 1, 1))
                bones['head'] = (_rx(-pitch - math.radians(26) * (1 - 0.6 * a)) @ _rz(head_yaw * (1 - a)), (0, 0, 0), (1, 1, 1))
                bones['tail'] = (_rx(math.radians(-20) * (1 - wing_w)), (0, 0, 0), (1.0 + 0.35 * wing_w, 0.85 + 0.15 * wing_w, 1))
                for side in 'RL':
                    bones[f'leg.{side}'] = (_rx(-pitch), (0, 0, 0), (1, 1, 1))
                qa, sa, qh, sh = self._wing_fold(kit)
                if wing_w > 0:
                    qa2, sa2, qh2, sh2 = self._wing_flap(e=math.radians(60), sweep=math.radians(15), fold=0.2)
                    qa, qh = qa.slerp(qa2, wing_w), qh.slerp(qh2, wing_w)
                    sa = tuple(x + (y - x) * wing_w for x, y in zip(sa, sa2))
                    sh = tuple(x + (y - x) * wing_w for x, y in zip(sh, sh2))
                self._put_wings(bones, qa, sa, qh, sh)
            else:
                if m == 'pre':
                    q_obj, loc = Quaternion(), pos[f]
                    out.append(dict(loc=loc, rot=q_obj, bones=self._rest_bones(), hide=True))
                    continue
                tf = (f - launch) / fps                             # s since the push-off
                v = pos[f + 1] - pos[max(0, f - 1)]
                fw = v.normalized() if v.length > 1e-6 else Vector((math.sin(-self.yaw), math.cos(self.yaw), 0))
                # the body's pitch follows the climb, clamped; nose up during the first strong beats
                hz = math.hypot(fw.x, fw.y)
                climb = math.atan2(fw.z, hz)
                yaw = math.atan2(-fw.x, fw.y)
                strong = 1.0 - _ss(0.25, 0.7, tf) if not self.wheel else 0.0
                pitch = max(-0.6, min(0.7, climb * 0.8)) + math.radians(18) * strong
                q_obj = _rz(yaw) @ Quaternion((0, 1, 0), bank_s[f]) @ _rx(pitch)
                if tf < 0.17 and self.takeoff is not None:            # turn from the perched heading into the flight one
                    q_obj = _rz(self.yaw).slerp(q_obj, _ss(0.0, 0.17, tf))
                loc = pos[f]
                # wing beat: a phase integrated at the bird's rate (faster and bigger during the take-off beats)
                rate = self.rate * (1.0 + 0.18 * strong)
                phase += rate / fps
                gl = 0.0
                for g0, g1 in self.glides:
                    gl = max(gl, _ss(g0, g0 + 0.12, tf) * (1 - _ss(g1 - 0.1, g1, tf)))
                if self.wheel:
                    gl = max(gl, 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.6 + self.ph0 * 6))
                    gl = _ss(0.35, 0.75, gl)
                amp = math.radians(44 + 14 * strong) * (1 - gl)
                ph = phase % 1.0
                e = math.radians(12) * gl + math.radians(8) * (1 - gl) + amp * math.cos(2 * math.pi * ph)
                fold = max(0.0, math.sin(2 * math.pi * (ph - 0.5))) * (1 - gl)
                qa, sa, qh, sh = self._wing_flap(e=e, sweep=math.radians(4) + fold * math.radians(26), fold=fold)
                self._put_wings(bones, qa, sa, qh, sh)
                tuck = _ss(0.0, 0.25, tf) if self.takeoff is not None else 1.0
                bones['body'] = (Quaternion(), (0, 0, 0), (1, 1, 1))
                bones['neck'] = (_rx(math.radians(-6)), (0, 0, 0), (1, 1, 1))
                bones['head'] = (_rx(math.radians(6)), (0, 0, 0), (1, 1, 1))
                fan = 1.0 + 0.45 * max(strong, min(1.0, abs(bank_s[f]) / 0.6)) + 0.15 * gl
                bones['tail'] = (_rx(math.radians(-4 + 6 * strong)), (0, 0, 0), (fan, 1, 1))
                for side in 'RL':
                    bones[f'leg.{side}'] = (_rx(math.radians(-82) * tuck), (0, 0, 0), (1, 1 - 0.3 * tuck, 1 - 0.3 * tuck))
            out.append(dict(loc=loc, rot=q_obj, bones=bones, hide=hide))
        return out

    def _rest_bones(self):
        return {bn: (Quaternion(), (0, 0, 0), (1, 1, 1)) for bn in BONES}

    def _idle(self, tq):
        """perched life on twos: (yaw offset, hop height, head yaw, head bob 0/1)"""
        yaw_off, hop, head_yaw, bob = 0.0, 0.0, 0.0, 0.0
        for t0, kind, v in self.idle:
            if t0 > tq:
                break
            if kind == 'turn':
                head_yaw = v * math.radians(70)
            elif kind == 'bob' and tq - t0 < 0.17:
                bob = 1.0 if tq - t0 < 0.09 else -0.6
            elif kind == 'shuffle':
                yaw_off += v * math.radians(22)
                if tq - t0 < 0.17:
                    hop = 0.012
        return yaw_off, hop, head_yaw, bob

    def stand_height(self, kit):
        """object origin above the feet when perched (body pitched 28 deg, legs kept vertical)"""
        hip = Vector(BONES['leg.R'][0]) * S
        hip = _rx(math.radians(PERCH_PITCH)).to_matrix() @ hip
        return -(hip.z - kit.leg_len * 0.98) * self.size

    def _wing_fold(self, kit):
        return kit.q_fold, (0.7, 0.52, 1.0), Quaternion(), (0.42, 1.0, 1.0)

    def _wing_flap(self, e, sweep, fold):
        qa = _ry(-e) @ _rz(-sweep)                               # (+X wing) raise about the forward axis, sweep back
        qh = _rz(-fold * math.radians(42)) @ _ry(fold * math.radians(18))
        return qa, (1.0, 1.0, 1.0), qh, (1.0 - 0.28 * fold, 1.0, 1.0)

    def _put_wings(self, bones, qa, sa, qh, sh):
        bones['arm.R'] = (qa, (0, 0, 0), sa)
        bones['hand.R'] = (qh, (0, 0, 0), sh)
        bones['arm.L'] = (_mirror(qa), (0, 0, 0), sa)
        bones['hand.L'] = (_mirror(qh), (0, 0, 0), sh)


def near_lens_report(birds, cam_fn, nf, lens_fn=None, min_d=1.5):
    """the closest each bird comes to the lens while inside the frame (with a margin): [(name, frame, dist)], sorted"""
    rep = []
    for b in birds:
        ob = b.objects[0]
        best = (None, 1e9)
        act = ob.animation_data.action if ob.animation_data else None
        fcs = [act.fcurves.find('location', index=i) if act else None for i in range(3)]
        hfc = act.fcurves.find('hide_render') if act else None
        for f in range(nf):
            if hfc and hfc.evaluate(f) > 0.5:
                continue
            p = Vector([fcs[i].evaluate(f) if fcs[i] else ob.location[i] for i in range(3)])
            c, fw, rt, up, lens = cam_fn(f)
            d = p - c
            z = d.dot(fw)
            if z <= 0.02:
                continue
            hx = 18.0 / lens * 1.15
            hy = hx * 9 / 16
            if abs(d.dot(rt) / z) < hx and abs(d.dot(up) / z) < hy and d.length < best[1]:
                best = (f, d.length)
        rep.append((b.name, best[0], round(best[1], 2)))
    return sorted(rep, key=lambda r: r[2])


# ---------------------------------------------------------------------- studio test
if __name__ == '__main__':
    import sys, os
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = os.path.abspath(argv[0] if argv else 'pigeon_test')
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)

    def lin(h):
        h = h.lstrip('#')
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)
    MATS = {}

    def mat(hx):
        if hx in MATS:
            return MATS[hx]
        m = bpy.data.materials.new(hx)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(hx)
        b.inputs['Roughness'].default_value = 0.9
        b.inputs['Specular IOR Level'].default_value = 0.15
        MATS[hx] = m
        return m
    kit = Kit(sc, mat)
    print('PIGEON faces', kit.nfaces)
    birds = [Pigeon('side', perch=(-0.45, 0, 0), yaw=-90, size=1.0), Pigeon('front', perch=(0, 0, 0), yaw=180, size=1.0),
             Pigeon('back', perch=(0.45, 0, 0), yaw=0, size=1.0),
             Pigeon('fly', fly_t0=0, path=lambda u: Vector((-0.4 + 0.8 * u, 0.3, 0.35)), dur=4.0, size=1.0),
             Pigeon('fly2', fly_t0=0, path=lambda u: Vector((0.5, 0.3 - 0.8 * u, 0.4)), dur=4.0, size=1.0)]
    for b in birds:
        kit.bake(b, 48, 24)
    cam_d = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (0, -2.2, 0.4)
    cam.rotation_euler = (math.radians(84), 0, 0)
    cam_d.lens = 70
    sd = bpy.data.lights.new('sun', 'SUN')
    sd.energy = 3.0
    so = bpy.data.objects.new('sun', sd)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.6, 0.35, 1)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.eevee.use_gtao = True
    for f in (0, 3, 5, 9, 14):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'pigeon_{f:02d}.png')
        bpy.ops.render.render(write_still=True)
