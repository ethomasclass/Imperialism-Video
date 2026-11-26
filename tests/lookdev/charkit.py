# charkit: the reusable character base for the series (and later projects).
#   body      Blender Studio's CC0 primitive parts (a mannequin of low-poly pieces), shaped per character
#   skeleton  CMU-named FK bones placed from the parts' own geometry; one bone per body part
#   clothes   lofts sampled off the body's real silhouette with ray casts, so any garment fits any body;
#             weights blend across joints, so sleeves and bodices bend instead of breaking
#   face      the bundle's own eyes and lids kept (dark doe eyes in their sockets), nothing else
#   hair      a swept volume on the head's silhouette with a real hairline, plus styles (updo, short, bun)
#   motion    the kit's Walk and Idle retargeted by world-space direction; a pose helper; GLB export
# exec this file inside Blender 5.x, then: ch = Character(bundle, spec); ch.build(); ch.dress(...); ch.hair_updo(); ...
import bpy, bmesh, math, os, re
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
HERE_KIT = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()


def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


def pmat(name, hexcol, rough=0.85, spec=0.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    return m


def perp_basis(d):
    d = d.normalized()
    a = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(a).normalized()
    v = d.cross(u).normalized()
    return u, v


class Character:
    """one figure: parts, skeleton, clothes, hair. spec keys:
       height (m), widen: dict of z-fraction -> width factor (interpolated), head_scale, hand_scale, stoop (deg)"""

    def __init__(self, bundle, spec, name='figure', style='female_primitive_stylized'):
        self.bundle, self.spec, self.name, self.style = bundle, spec, name, style
        self.parts, self.J, self.garments = {}, {}, []
        self.M = {k: pmat(f'{name}_{k}', v) for k, v in spec.get('palette', {}).items()}

    # ------------------------------------------------------------ body
    def load(self):
        drop = self.spec.get('drop', ())
        with bpy.data.libraries.load(self.bundle, link=False) as (src, dst):
            names = [n for n in src.objects if self.style in n and not any(re.search(d, n) for d in drop)]
            NAMES = tuple(names)
            dst.objects = names
        for n in NAMES:
            o = bpy.data.objects.get(n)
            if o is not None and o.type == 'MESH':
                sc.collection.objects.link(o)
                self.parts[n.replace('GEO-', '').replace('_' + self.style, '')] = o
        bpy.context.view_layer.update()
        MW = {k: o.matrix_world.copy() for k, o in self.parts.items()}
        for k, o in self.parts.items():
            o.modifiers.clear()
            o.data = o.data.copy()
        for k, o in self.parts.items():
            o.parent = None
            o.matrix_world = MW[k]
        bpy.context.view_layer.update()
        for o in self.parts.values():
            bpy.context.view_layer.objects.active = o
            for ob in bpy.data.objects:
                ob.select_set(ob is o)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        # centre on the origin, feet on the floor, then scale to height
        lo, hi = self._bounds(self.parts.values())
        shift = Vector(((lo.x + hi.x) / 2, 0.0, lo.z))
        self.H0 = hi.z - lo.z
        self.H = self.spec.get('height', 1.70)
        s = self.H / self.H0
        self.s = s
        for o in self.parts.values():
            for v in o.data.vertices:
                v.co = (v.co - shift) * s
            o.data.update()
        return self

    @staticmethod
    def _bounds(obs):
        lo, hi = Vector((9, 9, 9)), Vector((-9, -9, -9))
        for o in obs:
            for v in o.data.vertices:
                lo = Vector(map(min, lo, v.co))
                hi = Vector(map(max, hi, v.co))
        return lo, hi

    def shape(self):
        """per-character proportions: a width curve over height, head and hand scale, stoop"""
        H = self.H
        curve = sorted(self.spec.get('widen', {0.0: 1.0, 1.0: 1.0}).items())

        def widen(z):
            t = max(0.0, min(1.0, z / H))
            for (t0, w0), (t1, w1) in zip(curve, curve[1:]):
                if t0 <= t <= t1:
                    u = (t - t0) / max(1e-6, t1 - t0)
                    return w0 + (w1 - w0) * (0.5 - 0.5 * math.cos(math.pi * u))
            return curve[-1][1]
        head_keys = ('head', 'ear', 'nose', 'eye', 'eyelid')
        hand_keys = ('hand', 'finger', 'thumb')
        for k, o in self.parts.items():
            is_head = any(k.startswith(h) for h in head_keys)
            is_hand = any(k.startswith(h) for h in hand_keys)
            if is_head:
                c = self._centre(self.parts['head'])
                sh = self.spec.get('head_scale', 1.0)
                for v in o.data.vertices:
                    v.co = c + (v.co - c) * sh
            elif is_hand:
                side = '.L' if k.endswith('.L') else '.R'
                c = self._centre(self.parts['hand' + side])
                sh = self.spec.get('hand_scale', 1.0)
                for v in o.data.vertices:
                    v.co = c + (v.co - c) * sh
            else:
                for v in o.data.vertices:
                    w = widen(v.co.z)
                    v.co = Vector((v.co.x * w, v.co.y * (1.0 + (w - 1.0) * 1.1), v.co.z))
            o.data.update()
        return self

    def _centre(self, o):
        lo, hi = self._bounds([o])
        return (lo + hi) / 2

    def _ends(self, o, near):
        lo, hi = self._bounds([o])
        c = (lo + hi) / 2
        axis = max(range(3), key=lambda i: hi[i] - lo[i])
        e1, e2 = c.copy(), c.copy()
        e1[axis], e2[axis] = lo[axis], hi[axis]
        return (e1, e2) if (e1 - near).length < (e2 - near).length else (e2, e1)

    # ------------------------------------------------------------ skeleton
    def skeleton(self):
        P, J = self.parts, self.J
        lo, hi = self._bounds([P['pelvis']])
        J['Hips'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + (hi.z - lo.z) * 0.5))
        J['LowerBack'] = self._centre(P['belly']) + Vector((0, 0, -0.03))
        lo, hi = self._bounds([P['chest']])
        J['Spine'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.02))
        J['Spine1'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - 0.05))
        lo, hi = self._bounds([P['neck']])
        J['Neck'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.03))
        J['Neck1'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - 0.03))
        lo, hi = self._bounds([P['head']])
        J['Head'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 + 0.01, lo.z + 0.03))
        J['HeadTop'] = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))
        for side, sfx in (('Left', '.L'), ('Right', '.R')):
            sh, ua, la, hd, ul, ll, ft = (P[k + sfx] for k in ('shoulder', 'arm_upper', 'arm_lower', 'hand', 'leg_upper', 'leg_lower', 'foot'))
            shc = self._centre(sh)
            J[side + 'Shoulder'] = Vector((J['Spine1'].x + (0.02 if side == 'Left' else -0.02), J['Spine1'].y, J['Spine1'].z + 0.03))
            a0, a1 = self._ends(ua, shc)
            J[side + 'Arm'] = shc + (a0 - shc) * 0.35
            e0, e1 = self._ends(la, a1)
            J[side + 'ForeArm'] = (a1 + e0) / 2
            h0, h1 = self._ends(hd, e1)
            J[side + 'Hand'] = (e1 + h0) / 2
            J[side + 'HandEnd'] = h1
            u0, u1 = self._ends(ul, J['Hips'])
            c = self._centre(ul)
            J[side + 'UpLeg'] = Vector((c.x, c.y, u0.z))
            k0, k1 = self._ends(ll, u1)
            J[side + 'Leg'] = (u1 + k0) / 2
            flo, fhi = self._bounds([ft])
            J[side + 'Foot'] = Vector((self._centre(ft).x, k1.y, k1.z))
            J[side + 'ToeBase'] = Vector((self._centre(ft).x, flo.y + 0.05, flo.z + 0.015))
            J[side + 'ToeEnd'] = Vector((self._centre(ft).x, flo.y, flo.z + 0.01))
        chain = [('Hips', 'LowerBack', None), ('LowerBack', 'Spine', 'Hips'), ('Spine', 'Spine1', 'LowerBack'), ('Spine1', 'Neck', 'Spine'),
                 ('Neck', 'Neck1', 'Spine1'), ('Neck1', 'Head', 'Neck'), ('Head', 'HeadTop', 'Neck1')]
        for side in ('Left', 'Right'):
            chain += [(side + 'Shoulder', side + 'Arm', 'Spine1'), (side + 'Arm', side + 'ForeArm', side + 'Shoulder'), (side + 'ForeArm', side + 'Hand', side + 'Arm'),
                      (side + 'Hand', side + 'HandEnd', side + 'ForeArm'), (side + 'UpLeg', side + 'Leg', 'Hips'), (side + 'Leg', side + 'Foot', side + 'UpLeg'),
                      (side + 'Foot', side + 'ToeBase', side + 'Leg'), (side + 'ToeBase', side + 'ToeEnd', side + 'Foot')]
        arm = bpy.data.objects.new(self.name, bpy.data.armatures.new(self.name))
        sc.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        eb = arm.data.edit_bones
        made = {}
        for n, t, p in chain:
            b = eb.new(n)
            b.head, b.tail = J[n], J[t]
            made[n] = b
        for n, t, p in chain:
            if p:
                made[n].parent = made[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.arm = arm
        self.BONES = [b.name for b in arm.data.bones]
        # one bone per part
        BONE_OF = [('eyelid', 'Head'), ('eye', 'Head'), ('head', 'Head'), ('ear', 'Head'), ('nose', 'Head'), ('neck', 'Neck'), ('chest', 'Spine1'), ('breast', 'Spine1'),
                   ('shoulder', 'Shoulder'), ('belly', 'LowerBack'), ('pelvis', 'Hips'), ('arm_upper', 'Arm'), ('arm_lower', 'ForeArm'), ('hand', 'Hand'),
                   ('finger', 'Hand'), ('thumb', 'Hand'), ('leg_upper', 'UpLeg'), ('leg_lower', 'Leg'), ('foot', 'Foot'), ('toe', 'ToeBase')]
        SIDED = {'Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase'}
        for k, o in self.parts.items():
            side = 'Left' if k.endswith('.L') else ('Right' if k.endswith('.R') else '')
            bn = next((b for key, b in BONE_OF if k.startswith(key)), 'Hips')
            self.attach(o, (side + bn) if bn in SIDED else bn)
        # join the skin parts into one body (eyes and lids stay separate for their own materials)
        skin = [o for k, o in self.parts.items() if not k.startswith(('eye', 'eyelid'))]
        bpy.context.view_layer.objects.active = skin[0]
        for ob in bpy.data.objects:
            ob.select_set(ob in skin)
        bpy.ops.object.join()
        self.body = bpy.context.active_object
        self.body.name = self.name + '_body'
        self.body.modifiers.clear()
        md = self.body.modifiers.new('arm', 'ARMATURE')
        md.object = arm
        self.body.parent = arm
        self.body.data.materials.clear()
        self.body.data.materials.append(self.M['skin'])
        for p in self.body.data.polygons:
            p.use_smooth = False
        self.eyes = [o for k, o in self.parts.items() if k.startswith('eye') and not k.startswith('eyelid')]
        self.lids = [o for k, o in self.parts.items() if k.startswith('eyelid')]
        for o in self.eyes:
            o.data.materials.clear()
            o.data.materials.append(self.M['eye'])
            for p in o.data.polygons:
                p.use_smooth = True
        for o in self.lids:
            o.data.materials.clear()
            o.data.materials.append(self.M['skin'])
            for p in o.data.polygons:
                p.use_smooth = False
        me = self.body.data
        self.bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        return self

    def attach(self, ob, bone):
        vg = ob.vertex_groups.new(name=bone)
        vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        md = ob.modifiers.new('arm', 'ARMATURE')
        md.object = self.arm
        ob.parent = self.arm
        return ob

    def bone(self, n):
        b = self.arm.data.bones[n]
        return Vector(b.head_local), Vector(b.tail_local)

    # ------------------------------------------------------------ clothes: lofts sampled off the body
    def radius(self, origin, direction, n=12, fallback=0.05, offset=0.0, max_d=0.8):
        """the body's silhouette around an axis point: distance to the skin in n directions perpendicular to `direction`"""
        u, v = perp_basis(direction)
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            d = (u * math.cos(a) + v * math.sin(a)).normalized()
            hit = self.bvh.ray_cast(origin + d * 0.002, d, max_d)
            r = hit[3] if hit[0] is not None else fallback
            out.append((d, r + offset))
        return out

    def loft(self, name, rings, weights, mat, cap_bottom=False, cap_top=False, thickness=0.008, extra_mats=()):
        """rings: lists of points (same count); weights: per ring, dict bone->w"""
        n = len(rings[0])
        verts = [p for r in rings for p in r]
        faces = []
        for k in range(len(rings) - 1):
            for i in range(n):
                a_, b_ = k * n + i, k * n + (i + 1) % n
                faces.append((a_, b_, b_ + n, a_ + n))
        if cap_bottom:
            faces.append(tuple(range(n))[::-1])
        if cap_top:
            faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in verts], [], faces)
        me.update()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        for m in extra_mats:
            ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.use_smooth = False
        for k, w in enumerate(weights):
            for bn, val in w.items():
                if val > 0.001:
                    (ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)).add(list(range(k * n, (k + 1) * n)), val, 'REPLACE')
        md = ob.modifiers.new('arm', 'ARMATURE')
        md.object = self.arm
        ob.parent = self.arm
        if thickness:
            sm = ob.modifiers.new('solid', 'SOLIDIFY')
            sm.thickness, sm.offset = thickness, 1.0
            ob.modifiers.move(len(ob.modifiers) - 1, 0)
        self.garments.append(ob)
        return ob

    @staticmethod
    def blend(bones_along, t, soft=0.06):
        """bones_along: [(bone, t0, t1)] along a parameter; weights blend over `soft` around each joint"""
        w = {}
        for bn, t0, t1 in bones_along:
            a = min(1.0, max(0.0, (t - t0 + soft) / soft)) if t0 > 0 else 1.0
            b = min(1.0, max(0.0, (t1 - t + soft) / soft)) if t1 < 1 else 1.0
            val = min(a, b)
            if val > 0:
                w[bn] = val
        tot = sum(w.values()) or 1.0
        return {k: v / tot for k, v in w.items()}

    def tube(self, name, joints, bones, radial, mat, n=12, steps=6, thickness=0.008, cap_bottom=False, cap_top=False, extra_mats=(), mat_rule=None):
        """a sleeve/legging: rings around the chain of joints, radius sampled from the body times/plus a profile.
           joints: [p0, p1, ...]; bones: bone per segment; radial(t, r) -> radius; mat_rule(t) -> material index"""
        rings, weights, ts = [], [], []
        total = sum((joints[i + 1] - joints[i]).length for i in range(len(joints) - 1))
        acc = 0.0
        segs = [(bones[i], acc / total if False else None) for i in range(len(bones))]
        along = []
        for i in range(len(bones)):
            L = (joints[i + 1] - joints[i]).length
            along.append((bones[i], acc / total, (acc + L) / total))
            acc += L
        for i in range(len(joints) - 1):
            p0, p1 = joints[i], joints[i + 1]
            d = (p1 - p0).normalized()
            for k in range(steps + (1 if i == len(joints) - 2 else 0)):
                u = k / steps
                c = p0 + (p1 - p0) * u
                t = along[i][1] + (along[i][2] - along[i][1]) * u
                samples = self.radius(c, d, n=n, fallback=0.04)
                rings.append([tuple(c + dd * radial(t, r)) for dd, r in samples])
                weights.append(self.blend(along, t))
                ts.append(t)
        ob = self.loft(name, rings, weights, mat, cap_bottom=cap_bottom, cap_top=cap_top, thickness=thickness, extra_mats=extra_mats)
        if mat_rule:
            for p in ob.data.polygons:
                k = p.index // n
                p.material_index = mat_rule(ts[min(k, len(ts) - 1)])
        return ob

    # ------------------------------------------------------------ hair
    def hair_updo(self, mat, mat2, thickness=(0.012, 0.03), chignon=True):
        """a swept volume on the head: a real hairline (high at the brow, down at the temples and nape), fuller at the crown
           and back, a centre parting, and a chignon low at the back"""
        hh, ht = self.bone('Head')
        top = ht.z + 0.012
        eye_z = sum(self._centre(e).z for e in self.eyes) / len(self.eyes)
        hl_front = eye_z + 0.085
        hl_temple = eye_z + 0.05
        hl_nape = hh.z - 0.01
        n, levels = 16, 7
        rings, weights = [], []
        for k in range(levels + 1):
            u = k / levels
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n
                d = Vector((math.sin(a), -math.cos(a), 0))            # a=0 is the face (-y)
                front = max(0.0, -d.y)                                  # 1 at the brow, 0 at the sides, -1 at the back
                back = max(0.0, d.y)
                hairline = hl_front * front + hl_temple * (1 - front - back) + hl_nape * back
                z = hairline + (top - hairline) * (0.5 - 0.5 * math.cos(math.pi * u)) if k < levels else top
                c = Vector((hh.x, hh.y + 0.01, z))
                hit = self.bvh.ray_cast(c, d, 0.4)
                r = hit[3] if hit[0] is not None else 0.1
                th = thickness[0] + (thickness[1] - thickness[0]) * (0.3 * back + 0.7 * u)
                part = 1.0 - 0.45 * math.exp(-(a / 0.18) ** 2) if u > 0.3 else 1.0     # the centre parting
                rr = r + th * part * (0.35 + 0.65 * min(1.0, u * 2.5))
                ring.append(tuple(c + d * rr))
            if k == levels:
                ring = [tuple(Vector((hh.x, hh.y + 0.03, top)) + Vector((math.sin(2 * math.pi * i / n), -math.cos(2 * math.pi * i / n), 0)) * 0.03) for i in range(n)]
            rings.append(ring)
            weights.append({'Head': 1.0})
        hair = self.loft(self.name + '_hair', rings, weights, mat, cap_top=True, thickness=0.0)
        if chignon:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.045, location=(hh.x, hh.y + 0.105, hh.z + 0.035))
            bun = bpy.context.active_object
            bun.name = self.name + '_chignon'
            bun.scale = (1.15, 0.85, 0.8)
            bun.data.materials.append(mat2)
            for p in bun.data.polygons:
                p.use_smooth = False
            self.attach(bun, 'Head')
            self.garments.append(bun)
        return hair

    # ------------------------------------------------------------ motion
    def retarget(self, qsrc, actions=('Walk', 'Idle'), steps=(1, 4)):
        arm = self.arm
        with bpy.data.libraries.load(qsrc, link=False) as (src, dst):
            dst.objects = ['Human Armature']
            dst.actions = list(actions)
        qa = bpy.data.objects['Human Armature']
        sc.collection.objects.link(qa)
        qa.animation_data_create()
        qa.scale = (1.7 / 5.55,) * 3
        qa.hide_render = True
        bpy.context.view_layer.update()
        MAP = {'Hips': 'Hips', 'Spine': 'LowerBack', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Neck', 'Head': 'Head',
               'LeftShoulder': 'LeftShoulder', 'LeftArm': 'LeftArm', 'LeftForeArm': 'LeftForeArm', 'LeftHand': 'LeftHand',
               'RightShoulder': 'RightShoulder', 'RightArm': 'RightArm', 'RightForeArm': 'RightForeArm', 'RightHand': 'RightHand',
               'LeftUpLeg': 'LeftUpLeg', 'LeftLeg': 'LeftLeg', 'LeftFoot': 'LeftFoot', 'LeftToeBase': 'LeftToeBase',
               'RightUpLeg': 'RightUpLeg', 'RightLeg': 'RightLeg', 'RightFoot': 'RightFoot', 'RightToeBase': 'RightToeBase'}
        ORDER = [b.name for b in arm.data.bones]
        out = {}
        for action_name, step in zip(actions, steps):
            qa.animation_data.action = bpy.data.actions[action_name]
            act = bpy.data.actions.new(action_name)
            arm.animation_data_create()
            arm.animation_data.action = act
            f0, f1 = bpy.data.actions[action_name].frame_range
            Aq, Am = qa.matrix_world, arm.matrix_world
            rf = Aq @ qa.data.bones['LeftToeBase'].head_local - Aq @ qa.data.bones['LeftFoot'].head_local
            rf.z = 0
            G = rf.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()
            rest_q = {b.name: G @ (Aq @ b.matrix_local).to_3x3() for b in qa.data.bones}
            rest_m = {b.name: (Am @ b.matrix_local).to_3x3() for b in arm.data.bones}
            hip_rest_q = G @ (Aq @ qa.data.bones['Hips'].head_local)
            sc.frame_set(int(f0))
            bpy.context.view_layer.update()
            fwd = G @ ((Aq @ qa.pose.bones['LeftToeBase'].matrix).translation - (Aq @ qa.pose.bones['LeftFoot'].matrix).translation)
            fwd.z = 0
            Rfix = fwd.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()
            for f in range(int(f0), int(math.ceil(f1)) + 1, step):
                sc.frame_set(f)
                for pb in arm.pose.bones:
                    pb.rotation_mode = 'QUATERNION'
                    pb.rotation_quaternion = (1, 0, 0, 0)
                    pb.location = (0, 0, 0)
                bpy.context.view_layer.update()
                for mb in ORDER:
                    src = next((k for k, v in MAP.items() if v == mb), None)
                    if src is None:
                        continue
                    pb, qpb = arm.pose.bones[mb], qa.pose.bones[src]
                    Rw = (G @ (Aq @ qpb.matrix).to_3x3()) @ rest_q[src].inverted()
                    Ra = (rest_m[mb] @ Vector((0, 1, 0))).rotation_difference(rest_q[src] @ Vector((0, 1, 0))).to_matrix()
                    target = Rfix @ Rw @ Ra @ rest_m[mb]
                    cur = (Am @ pb.matrix).to_3x3()
                    pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ (cur.inverted() @ target)).to_quaternion()
                    if mb == 'Hips':
                        dd = Rfix @ (G @ (Aq @ qpb.matrix).translation - hip_rest_q) * (self.H / 1.7)
                        pb.location = (Am.to_3x3() @ rest_m['Hips']).inverted() @ dd
                        pb.keyframe_insert('location', frame=f)
                    bpy.context.view_layer.update()
                    pb.keyframe_insert('rotation_quaternion', frame=f)
            for fc in self._fcurves(act):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
            act.use_fake_user = True
            out[action_name] = act
        self.qa = qa
        return out

    @staticmethod
    def _fcurves(act):
        if hasattr(act, 'fcurves'):
            return list(act.fcurves)
        return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]

    def pose_action(self, name, aims, eulers=()):
        """a still pose: aims = [(bone, world direction)] applied in order; eulers = [(bone, (x, y, z) degrees)]"""
        arm = self.arm
        act = bpy.data.actions.new(name)
        arm.animation_data_create()
        arm.animation_data.action = act
        sc.frame_set(0)
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        for bn, d in aims:
            pb = arm.pose.bones[bn]
            bpy.context.view_layer.update()
            Mw = (arm.matrix_world @ pb.matrix).to_3x3()
            cur = (Mw @ Vector((0, 1, 0))).normalized()
            Rw = cur.rotation_difference(Vector(d).normalized()).to_matrix()
            pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ (Mw.inverted() @ Rw @ Mw)).to_quaternion()
        for bn, (x, y, z) in eulers:
            pb = arm.pose.bones[bn]
            q = pb.rotation_quaternion.copy()
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
            e = pb.rotation_euler.to_quaternion()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q @ e
        bpy.context.view_layer.update()
        for pb in arm.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=0)
        arm.pose.bones['Hips'].keyframe_insert('location', frame=0)
        act.use_fake_user = True
        return act

    # ------------------------------------------------------------ export
    def all_parts(self):
        return [self.body] + self.eyes + self.lids + self.garments

    def export(self, assets, stem, static_action=None):
        parts = self.all_parts()
        for ob in bpy.data.objects:
            ob.select_set(ob in parts or ob is self.arm)
        if static_action:
            self.arm.animation_data.action = static_action
        sc.frame_set(0)
        bpy.ops.export_scene.gltf(filepath=os.path.join(assets, stem + '_rig.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                                  export_materials='EXPORT', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_nla_strips=False,
                                  export_force_sampling=True, export_frame_step=2)
        for ob in parts:
            bpy.context.view_layer.objects.active = ob
            for o in bpy.data.objects:
                o.select_set(o is ob)
            bpy.ops.object.convert(target='MESH')
            mw = ob.matrix_world.copy()
            ob.parent = None
            ob.matrix_world = mw
        for ob in bpy.data.objects:
            ob.select_set(ob in parts)
        bpy.ops.export_scene.gltf(filepath=os.path.join(assets, stem + '_window.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                                  export_materials='EXPORT', export_animations=False, export_skins=False)
