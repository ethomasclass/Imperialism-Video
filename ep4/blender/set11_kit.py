# SET 11 kit: geometry and material helpers, the card system (static, swapping and walking cards from the cut sprite
# sets, on twos, billboarded to the camera per frame), fast fcurve baking, and the decree prop. exec'd by set11_haiti.py
# into its globals (expects sc, FPS, NK, SPR, KF to exist).
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def link(ob):
    sc.collection.objects.link(ob)
    return ob


def mesh_ob(name, verts, faces, m=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if m:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    return link(ob)


def box(name, c, s, m=None, rot=0.0, bevel=0.0):
    """box centred at c with full sizes s, yaw rot (radians)"""
    x, y, z = (v / 2 for v in s)
    vs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_ob(name, vs, fs, m)
    ob.location = c
    ob.rotation_euler = (0, 0, rot)
    if bevel:
        md = ob.modifiers.new('bv', 'BEVEL')
        md.width, md.segments, md.limit_method = bevel, 1, 'NONE'
    return ob


def bm_box(bm, c, s, rot=None):
    """add a box into a bmesh (c centre, s sizes, rot a Matrix or None)"""
    r = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=r['verts'])


def bm_ob(name, bm, m=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if m:
        me.materials.append(m)
    return link(bpy.data.objects.new(name, me))


def cyl(name, c, r, h, m=None, n=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = bm_ob(name, bm, m)
    ob.location = (c[0], c[1], c[2] + h / 2)
    return ob


def poly_wall(name, outline, thick, m, origin=(0, 0, 0), yaw=0.0):
    """an extruded flat polygon: outline [(u, v)] in the wall's plane (u along, v up), thickness along the normal"""
    bm = bmesh.new()
    vs = [bm.verts.new((u, 0.0, v)) for u, v in outline]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = bm_ob(name, bm, m)
    ob.location = origin
    ob.rotation_euler = (0, 0, yaw)
    return ob


def arch_pts(cx, spring, r, n=14, top=True):
    return [(cx + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


# ------------------------------------------------------------------ materials: the texture pass
# One shader per surface kind; every object gets its own copy (per-object variation through Object Info random).
_MATS = {}


def _n(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _mix(nt, a, b, fac=1.0, mode='MULTIPLY'):
    m = _n(nt, 'ShaderNodeMixRGB', blend_type=mode)
    if isinstance(fac, float):
        m.inputs['Fac'].default_value = fac
    else:
        nt.links.new(fac, m.inputs['Fac'])
    for i, s in ((1, a), (2, b)):
        if isinstance(s, tuple):
            m.inputs[i].default_value = s + (1,) if len(s) == 3 else s
        else:
            nt.links.new(s, m.inputs[i])
    return m.outputs[0]


def _ramp(nt, src, stops):
    r = _n(nt, 'ShaderNodeValToRGB')
    nt.links.new(src, r.inputs[0])
    el = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = el[i] if i < len(el) else el.new(p)
        e.position = p
        e.color = c + (1,) if len(c) == 3 else c
    return r.outputs[0]


def surf(name, hexc, rough=0.85, facet=0.07, blot=0.10, grime=0.0, grime_h=0.35, streak=0.0, grain=None, plank=None,
         dust_top=0.0, spec=0.0, joints=None, wear=None, worn_path=None):
    """a painted / wooden surface: base colour x world-space facets x blotches at 3 scales x a grime band near the floor
    x vertical water streaks x wood grain (axis 'x'/'y'/'z') x planks (dict w, l, axis) x paler tops (dust) x joint lines
    (dict axis, every) x a worn pale path (fn of position -> a mask; given as (x0, x1) on world x)"""
    key = name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = spec
    tc = _n(nt, 'ShaderNodeTexCoord')
    oi = _n(nt, 'ShaderNodeObjectInfo')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    base = srgb(hexc)
    col = _n(nt, 'ShaderNodeRGB')
    col.outputs[0].default_value = base + (1,)
    out = col.outputs[0]
    # per-object value jitter +-4 %
    jit = _ramp(nt, oi.outputs['Random'], [(0.0, (0.96,) * 3), (1.0, (1.04,) * 3)])
    out = _mix(nt, out, jit)
    if facet:
        vo = _n(nt, 'ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = 0.9
        nt.links.new(geo.outputs['Position'], vo.inputs['Vector'])
        f = _ramp(nt, vo.outputs['Color'], [(0.0, (1 - facet,) * 3), (1.0, (1 + facet,) * 3)])
        out = _mix(nt, out, f)
    if blot:
        for sc_, amt in ((0.35, 1.0), (1.6, 0.7), (6.0, 0.45)):
            no = _n(nt, 'ShaderNodeTexNoise')
            no.inputs['Scale'].default_value = sc_
            no.inputs['Detail'].default_value = 3.0
            nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
            f = _ramp(nt, no.outputs['Fac'], [(0.35, (1 - blot * amt,) * 3), (0.65, (1 + blot * amt * 0.5,) * 3)])
            out = _mix(nt, out, f)
    if grain:
        wv = _n(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction=grain.upper())
        wv.inputs['Scale'].default_value = 7.0
        wv.inputs['Distortion'].default_value = 6.0
        wv.inputs['Detail'].default_value = 2.0
        nt.links.new(geo.outputs['Position'], wv.inputs['Vector'])
        f = _ramp(nt, wv.outputs['Fac'], [(0.0, (0.84,) * 3), (0.5, (1.0,) * 3), (1.0, (0.9,) * 3)])
        out = _mix(nt, out, f)
    if plank:
        mp = _n(nt, 'ShaderNodeMapping')
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        if plank.get('axis', 'y') == 'y':
            mp.inputs['Scale'].default_value = (1 / plank['w'], 1 / plank['l'], 1)
        else:
            mp.inputs['Scale'].default_value = (1 / plank['l'], 1 / plank['w'], 1)
            mp.inputs['Rotation'].default_value = (0, 0, 0)
        br = _n(nt, 'ShaderNodeTexBrick')
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = plank.get('gap', 0.015)
        br.inputs['Brick Width'].default_value = 1.0
        br.inputs['Row Height'].default_value = 1.0
        br.offset = 0.37
        br.inputs['Color1'].default_value = (1.06, 1.06, 1.06, 1)
        br.inputs['Color2'].default_value = (0.9, 0.9, 0.9, 1)
        br.inputs['Mortar'].default_value = (0.45, 0.42, 0.4, 1)
        if plank.get('axis', 'y') == 'y':
            sw = _n(nt, 'ShaderNodeSeparateXYZ')
            cb = _n(nt, 'ShaderNodeCombineXYZ')
            nt.links.new(mp.outputs[0], sw.inputs[0])
            nt.links.new(sw.outputs['Y'], cb.inputs['X'])
            nt.links.new(sw.outputs['X'], cb.inputs['Y'])
            nt.links.new(cb.outputs[0], br.inputs['Vector'])
        else:
            nt.links.new(mp.outputs[0], br.inputs['Vector'])
        out = _mix(nt, out, br.outputs['Color'])
    if joints:
        ax = joints['axis'].upper()
        mt = _n(nt, 'ShaderNodeMath', operation='WRAP')
        nt.links.new(sep.outputs[ax], mt.inputs[0])
        mt.inputs[1].default_value = 0.0
        mt.inputs[2].default_value = joints['every']
        f = _ramp(nt, mt.outputs[0], [(0.0, (0.72,) * 3), (0.012 / joints['every'], (1.0,) * 3)])
        out = _mix(nt, out, f)
    if streak:
        no = _n(nt, 'ShaderNodeTexNoise')
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (9.0, 9.0, 0.25)
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        no.inputs['Scale'].default_value = 2.0
        f = _ramp(nt, no.outputs['Fac'], [(0.55, (1.0,) * 3), (0.72, (1 - streak,) * 3)])
        out = _mix(nt, out, f)
    if grime:
        f = _ramp(nt, sep.outputs['Z'], [(0.0, (1 - grime,) * 3), (grime_h, (1.0,) * 3)])
        out = _mix(nt, out, f)
    if dust_top:
        sn = _n(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], sn.inputs[0])
        f = _ramp(nt, sn.outputs['Z'], [(0.6, (1.0,) * 3), (0.95, (1 + dust_top,) * 3)])
        out = _mix(nt, out, f)
    if worn_path:
        x0, x1, amt = worn_path
        ab = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE')
        nt.links.new(sep.outputs['X'], ab.inputs[0])
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.2
        nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
        ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
        nt.links.new(no.outputs['Fac'], ad.inputs[0])
        ad.inputs[1].default_value = 0.5
        nt.links.new(ab.outputs[0], ad.inputs[2])
        f = _ramp(nt, ad.outputs[0], [(x0, (1 + amt,) * 3), (x1, (1.0,) * 3)])
        out = _mix(nt, out, f)
    nt.links.new(out, b.inputs['Base Color'])
    _MATS[key] = m
    return m


def emat(name, hexc, s=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(hexc) + (1,)
    e.inputs['Strength'].default_value = s
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    m.shadow_method = 'NONE'          # (EEVEE legacy: glow panels, glass and motes cast no shadow)
    return m


def own(ob, tag=''):
    """per-object material copies (the texture pass is per object)"""
    for s in ob.material_slots:
        if s.material and s.material.users > 1:
            s.material = s.material.copy()
    return ob


def img_mat(name, path_or_img, rough=0.8, alpha=False, translucent=0.0, emit=0.0):
    img = path_or_img if isinstance(path_or_img, bpy.types.Image) else bpy.data.images.load(path_or_img, check_existing=True)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.1
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    surf_out = b.outputs['BSDF']
    if translucent:
        tr = nt.nodes.new('ShaderNodeBsdfTranslucent')
        nt.links.new(t.outputs['Color'], tr.inputs['Color'])
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = translucent
        nt.links.new(surf_out, mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        surf_out = mx.outputs[0]
    if emit:
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(t.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = emit
        ad = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(surf_out, ad.inputs[0])
        nt.links.new(em.outputs[0], ad.inputs[1])
        surf_out = ad.outputs[0]
    if alpha:
        tp = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(t.outputs['Alpha'], mx.inputs['Fac'])
        nt.links.new(tp.outputs[0], mx.inputs[1])
        nt.links.new(surf_out, mx.inputs[2])
        surf_out = mx.outputs[0]
        m.blend_method = 'CLIP'                 # (polish r3: hashed alpha crawled frame to frame)
        m.shadow_method = 'CLIP'
        m.alpha_threshold = 0.5
    nt.links.new(surf_out, nt.nodes['Material Output'].inputs['Surface'])
    m.use_backface_culling = False
    return m


def uv_planar(ob, axes=('x', 'y'), scale=1.0, off=(0, 0)):
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new()
    ul = me.uv_layers.active.data
    ia, ib = ('xyz'.index(axes[0]), 'xyz'.index(axes[1]))
    mw = ob.matrix_world
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            ul[li].uv = (v[ia] * scale + off[0], v[ib] * scale + off[1])


# ------------------------------------------------------------------ fcurve baking (fast keyframes)
def bake(idb, path, index, frames, values, interp='CONSTANT'):
    if idb.animation_data is None:
        idb.animation_data_create()
    ad = idb.animation_data
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    kp = fc.keyframe_points
    kp.add(len(frames))
    co = []
    for f, v in zip(frames, values):
        co += [float(f), float(v)]
    kp.foreach_set('co', co)
    for k in kp:
        k.interpolation = interp
    fc.update()


def bake_vec(idb, path, frames, vecs, n=3, interp='CONSTANT'):
    for i in range(n):
        bake(idb, path, i, frames, [v[i] for v in vecs], interp)


# ------------------------------------------------------------------ cards
_SETS, _CMAT = {}, {}
CARDS = []
SEATED_K = 0.79            # Flow drew the seated men as tall as the standing ones: a seated man's head is at ~0.76 of
RISE_K = 0.9               # his standing height (+ the cell's padding); rising ~0.88
HAT = {'ep4_officer': 1.06, 'ep4_gendarme': 1.05}   # standing card height / body height (hat crown above the head)


def sset(name):
    if name not in _SETS:
        d = os.path.join(SPR, 'c_' + name)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        _SETS[name] = (d, st, cells)
    return _SETS[name]


def card_mat(name, cell, sil=False):
    key = (name, cell, sil)
    if key not in _CMAT:
        d, st, cells = sset(name)
        img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
        m = bpy.data.materials.new(f'card_{name}_{cell}')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage')
        t.name = 'sprite' if not sil else 'spr_sil'     # (look_v2 skips a silhouette: no 'sprite' node)
        t.image = img
        t.interpolation = 'Cubic'
        oi = nt.nodes.new('ShaderNodeObjectInfo')
        tint = nt.nodes.new('ShaderNodeMixRGB')
        tint.blend_type = 'MULTIPLY'
        tint.inputs['Fac'].default_value = 1.0
        nt.links.new(t.outputs['Color'], tint.inputs[1])
        nt.links.new(oi.outputs['Color'], tint.inputs[2])
        nt.links.new(tint.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tint.outputs[0], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.45 if not sil else 0.0
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs['BSDF'], add.inputs[0])
        nt.links.new(em.outputs['Emission'], add.inputs[1])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        am = nt.nodes.new('ShaderNodeMath')
        am.operation = 'MULTIPLY'
        nt.links.new(t.outputs['Alpha'], am.inputs[0])
        nt.links.new(oi.outputs['Alpha'], am.inputs[1])
        nt.links.new(am.outputs[0], mix.inputs['Fac'])
        nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
        nt.links.new(add.outputs['Shader'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])
        # alpha CLIP, not HASHED: hashed alpha re-samples its noise every frame and the card edges and shadows crawled
        # (part of the walk flicker, Dec 4 polish). Cross-fades become clean 1-frame swaps on the twos.
        m.blend_method = 'CLIP'
        m.shadow_method = 'CLIP'
        m.alpha_threshold = 0.5
        m.use_backface_culling = False
        _CMAT[key] = (m, img.size[0], img.size[1])
    return _CMAT[key]


def cell_k(name, cell):
    g = cell[:2]
    if name.startswith('ep4_lawmaker') and g in ('pa', 'pb', 'pe', 'pf'):
        return SEATED_K
    if name.startswith('ep4_lawmaker') and g == 'pc':
        return RISE_K
    return 1.0


def card_scale(name, cell, height):
    """metres per pixel for this cell (the standing cell's height = height x HAT)"""
    d, st, cells = sset(name)
    ref = cells[st.get('stand', 's000') if st.get('stand', 's000') in cells else 's180']['h']
    return height * HAT.get(name, 1.0) / ref * cell_k(name, cell)


def pick(name, facing_deg, foot, campt, group=None):
    """(cell, flip) for a figure facing facing_deg (compass, 0 = +y) at foot, seen from campt (facing v3 tables)"""
    d, st, cells = sset(name)
    tab = st['pose_bearings'][group] if group else st.get('turn')
    f = Vector((math.sin(math.radians(facing_deg)), math.cos(math.radians(facing_deg))))
    cc = (Vector(campt).to_2d() - Vector(foot).to_2d()).normalized()
    a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
    best = min(tab, key=lambda t: abs((a - t[0] + 180) % 360 - 180))
    return best[1], bool(best[2]), abs(a)


def bearing(facing_deg, foot, campt):
    f = Vector((math.sin(math.radians(facing_deg)), math.cos(math.radians(facing_deg))))
    cc = (Vector(campt).to_2d() - Vector(foot).to_2d()).normalized()
    return math.degrees(math.acos(max(-1, min(1, f.dot(cc)))))


class Card:
    """a person: per frame a state (set, cell, flip, foot Vector, alpha, tint, lean). Every distinct (set, cell, flip) is
    its own quad; realise() bakes visibility, alpha, position (bottom centre at the foot) and the yaw toward the camera.
    Cross-fades: frames listing two states."""

    def __init__(self, nm, height=1.71, tint=(1, 1, 1), breath=(0.006, 3.2), seed=0, sil=False):
        self.nm, self.height, self.tint, self.sil = nm, height, tint, sil
        self.breath = breath
        self.ph = random.Random(seed or hash(nm)).random() * 6.28
        self.fr = {}               # f -> [(key, foot, alpha)]
        CARDS.append(self)

    def set(self, f, name, cell, flip, foot, alpha=1.0):
        self.fr.setdefault(f, []).append(((name, cell, bool(flip)), Vector(foot), alpha))

    def realise(self, cam_at):
        keys = []
        for f, sts in self.fr.items():
            for k, _, _ in sts:
                if k not in keys:
                    keys.append(k)
        frames = sorted(self.fr)
        self._cam = cam_at
        self.obs = {}
        for i, k in enumerate(keys):
            name, cell, flip = k
            m, W, H = card_mat(name, cell, self.sil)
            s = card_scale(name, cell, self.height)
            w, h = W * s, H * s
            ax = sset(name)[1].get('anchor', {}).get(cell, W / 2) * s      # the torso centroid sits on the foot point
            if flip:
                ax = w - ax
            me = bpy.data.meshes.new(f'{self.nm}_{i}')
            me.from_pydata([(-ax, 0, 0), (w - ax, 0, 0), (w - ax, 0, h), (-ax, 0, h)], [], [(0, 1, 2, 3)])
            ul = me.uv_layers.new()
            for j, l in enumerate(me.loops):
                ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
            me.materials.append(m)
            ob = link(bpy.data.objects.new(f'card_{self.nm}_{i}', me))
            ob['cardkey'] = '|'.join(map(str, k))
            self.obs[k] = ob
            vis, al, loc, rot, scl, col = [], [], [], [], [], []
            for f in frames:
                hit = [st for st in self.fr[f] if st[0] == k]
                if hit:
                    _, foot, a = hit[0]
                    to_c = Vector(cam_at(f)) - foot
                    yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
                    fwd = Vector((to_c.x, to_c.y, 0)).normalized()
                    # the newer drawing of a cross-fade a hair nearer the lens
                    nudge = fwd * (0.003 * self.fr[f].index(hit[0]))
                    b = 1 + self.breath[0] * math.sin(2 * math.pi * (f // 2 * 2) / FPS / self.breath[1] + self.ph)
                    vis.append(0)
                    loc.append(tuple(foot + nudge))
                    rot.append((0, 0, yaw))
                    scl.append((-1 if flip else 1, 1, b))
                    col.append(self.tint + (a,))
                else:
                    vis.append(1)
                    loc.append(loc[-1] if loc else (0, 0, -50))
                    rot.append(rot[-1] if rot else (0, 0, 0))
                    scl.append(scl[-1] if scl else (1, 1, 1))
                    col.append(self.tint + (0.0,))
            bake(ob, 'hide_render', 0, frames, vis)
            bake(ob, 'hide_viewport', 0, frames, vis)
            bake_vec(ob, 'location', frames, loc)
            bake_vec(ob, 'rotation_euler', frames, rot)
            bake_vec(ob, 'scale', frames, scl)
            bake_vec(ob, 'color', frames, col, n=4)
        return self.obs

    def cell_px_world(self, f, px, py):
        """world point of a cell pixel (x, y down) of the drawing shown at frame f (first state)"""
        (name, cell, flip), foot, _ = self.fr[f][0]
        _, W, H = card_mat(name, cell)
        s = card_scale(name, cell, self.height)
        to_c = Vector(cam_at(f)) - foot
        yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
        right = Vector((math.cos(yaw), math.sin(yaw), 0))
        sg = -1 if flip else 1
        ax = sset(name)[1].get('anchor', {}).get(cell, W / 2)
        return foot + right * sg * (px - ax) * s + Vector((0, 0, (H - py) * s))


def twos(f):
    return f - f % 2


def walk_states(card, name, cycle, p0, p1, f0, f1, cell_len, frames, stop_cell=None, ease_out=0.0, phase=0, flip=False,
                after=None, ones=False):
    """a straight walk p0 -> p1 between frames f0 and f1 (constant speed, or easing to a stop over the last ease_out of
    the path); the drawing steps by distance (one cell per cell_len metres, so the feet don't slide), root and drawing on
    twos. Before f0 the card stands at p0 (cycle[0]); after f1 it stands at p1 in stop_cell (or the last walk cell)."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    for f in frames:
        g = f if ones else twos(f)       # ones: the root glides every frame (walks down / up the lens, the camera
        if g <= f0:                      # following: on twos the card judders against the moving camera)
            u = 0.0
        elif g >= f1:
            u = 1.0
        else:
            t = (g - f0) / (f1 - f0)
            if ease_out:
                # constant speed then a cubic ease to rest over the last ease_out fraction of time
                e = ease_out
                v = 1.0 / (1 - e + e / 2)          # normalised speed
                u = v * t if t < 1 - e else v * (1 - e) + v * e * (1 - (1 - (t - (1 - e)) / e) ** 2) / 2
                u = min(1.0, u)
            else:
                u = t
        d = u * L
        pos = p0.lerp(p1, u)
        if g >= f1 and stop_cell:
            c, fl = stop_cell if isinstance(stop_cell, tuple) else (stop_cell, flip)
            if after:
                c, fl = after(f) or (c, fl)
            card.set(f, name, c, fl, pos)
        else:
            idx = (int(d / cell_len) + phase) % len(cycle)
            card.set(f, name, cycle[idx], flip, pos)
    return L / max(1, (f1 - f0)) * FPS


# ------------------------------------------------------------------ the decree: 21 x 27 cm, letter-folded in thirds
def decree(name, img_path, opens=(0.0, 0.0)):
    """three panels (top / middle / bottom, 9 cm each) of a 21 cm wide sheet. The middle panel is the object; the top
    and bottom panels are children hinged on its top and bottom edges. opens = (bottom, top) unfold angles in degrees
    (0 = folded flat onto the middle panel, 180 = flat open). Local axes: x across, z up the sheet, the face at -y."""
    m = img_mat(f'{name}_mat', img_path, rough=0.75, translucent=0.55)
    W, P, T = 0.21, 0.09, 0.0006

    def panel(nm, v0, v1, z0):
        me = bpy.data.meshes.new(nm)
        me.from_pydata([(-W / 2, 0, z0), (W / 2, 0, z0), (W / 2, 0, z0 + P), (-W / 2, 0, z0 + P)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        uvs = ((0, v0), (1, v0), (1, v1), (0, v1))
        for j, l in enumerate(me.loops):
            ul.data[j].uv = uvs[l.vertex_index]
        me.materials.append(m)
        ob = link(bpy.data.objects.new(nm, me))
        return ob
    mid = panel(name, 1 / 3, 2 / 3, -P / 2)
    bot = panel(name + '_bot', 0.0, 1 / 3, -P)            # hinge at its top edge (z 0 in its own space after offset)
    top = panel(name + '_top', 2 / 3, 1.0, 0.0)
    bot.parent = mid
    top.parent = mid
    bot.location = (0, 0, -P / 2)
    top.location = (0, 0, P / 2)
    set_decree(mid, *opens)
    return mid


def set_decree(mid, a_bot, a_top, f=None):
    bot, top = [c for c in mid.children if c.name.endswith('_bot')][0], [c for c in mid.children if c.name.endswith('_top')][0]
    # folded (0): the bottom panel folds up in front (-y side), the top panel folds down behind it
    bot.rotation_euler = (math.radians(-(180 - a_bot)), 0, 0)
    top.rotation_euler = (math.radians(180 - a_top) * 1.0, 0, 0)
    bot.location.y, top.location.y = -0.0007, 0.0007
    if f is not None:
        bot.keyframe_insert('rotation_euler', frame=f)
        top.keyframe_insert('rotation_euler', frame=f)
