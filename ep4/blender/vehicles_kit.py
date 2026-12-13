# Ep 4 vehicle and ship kit (Dec 4, 2026): period machines for the set builders, flat-faceted, with a texture pass.
# Log, API and accuracy sources: ep4/blender/NOTES_vehicles.md.
#
# Load it into its OWN namespace (its helper names would clash with set11_kit's box / cyl / surf):
#     VK = {'__name__': 'vehicles_kit'}
#     exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)
#     ship = VK['connecticut']('bb1', loc=(0, 0, 0), yaw=0.0)            # returns the root empty
#     more = [VK['instance'](ship, 'bb%d' % i, loc=(-420 * i, 0, 0)) for i in range(1, 16)]
#
# Conventions: metres, z up, FORWARD = +X, port = +Y. Ships: origin amidships on the waterline (z 0 = the sea).
# Rail vehicles: origin on the rail tops between the rails, at the vehicle's middle. Road vehicles and the JN-3: origin
# on the ground. Everything hangs off one root empty; root['vk'] is a dict of handles (object names, points in root
# space). Moving parts are separate objects; the pose functions (loco_pose, shovel_pose, spin ...) set or keyframe them.
# Materials: one set per vehicle call ('vk_<name>_<key>'), so every vehicle owns its copies (instances share them).
#
# Turntable (only this file's own test): VK_TURNTABLE=1 blender -b --python ... vehicles_kit.py -- <out_dir> [scale]
#   (ep4/tools/vehicles_turntable.sh runs it and builds the contact sheet).
import bpy, bmesh, math, os, sys, random, zlib, json
from mathutils import Vector, Matrix, Euler

COLLECTION = None                       # set to a bpy collection to build into it (default: the scene's collection)
PI = math.pi
R = math.radians


def set_collection(c):
    global COLLECTION
    COLLECTION = c


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def _link(ob):
    (COLLECTION or bpy.context.scene.collection).objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = _link(bpy.data.objects.new(name, None))
    e.empty_display_size = 0.4
    e.parent = parent
    e.location, e.rotation_euler = loc, rot
    return e


def _rot(rot):
    if rot is None:
        return Matrix.Identity(4)
    if isinstance(rot, Matrix):
        return rot.to_4x4()
    return Euler(rot, 'XYZ').to_matrix().to_4x4()


def _frame(z):
    z = z.normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = up.cross(z).normalized()
    return x, z.cross(x)


# ================================================================== materials: the texture pass
def _n(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _mix(nt, a, b, fac=1.0, mode='MULTIPLY'):
    m = _n(nt, 'ShaderNodeMixRGB', blend_type=mode)
    if isinstance(fac, (int, float)):
        m.inputs['Fac'].default_value = fac
    else:
        nt.links.new(fac, m.inputs['Fac'])
    for i, s in ((1, a), (2, b)):
        if isinstance(s, tuple):
            m.inputs[i].default_value = (s + (1,)) if len(s) == 3 else s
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
        e.color = (c, c, c, 1) if isinstance(c, (int, float)) else ((c + (1,)) if len(c) == 3 else c)
    return r.outputs[0]


def _math(nt, op, a, b=None, c=None):
    m = _n(nt, 'ShaderNodeMath', operation=op)
    for i, s in enumerate((a, b, c)):
        if s is None:
            continue
        if isinstance(s, (int, float)):
            m.inputs[i].default_value = s
        else:
            nt.links.new(s, m.inputs[i])
    return m.outputs[0]


def _xyz(nt, x, y, z=0.0):
    c = _n(nt, 'ShaderNodeCombineXYZ')
    for i, s in enumerate((x, y, z)):
        if isinstance(s, (int, float)):
            c.inputs[i].default_value = s
        else:
            nt.links.new(s, c.inputs[i])
    return c.outputs[0]


def vmat(name, col, rough=0.8, spec=0.1, facet=0.06, blot=0.07, plates=None, rivets=None, planks=None, vertical=False,
         grain=0.0, rust=0.0, soot=0.0, chips=0.0, chip_col='#4e3a30', rust_col='#84492a', grime=None, emit=0.0,
         alpha=None, wear=1.0):
    """A flat-faceted painted surface with the texture pass, all in OBJECT space (it travels with the vehicle):
    per-face tone steps (the 'fv' colour layer the Part writes) x blotches x plate seams (plates=(length, height, seam))
    x rivet dots along the seams (rivets=(spacing, radius, inset)) x planks (planks=(width, length); vertical=True for
    upright boards) x wood grain x worn paint chips x rust streaks x soot streaks x a grime band (grime=(z0, z1, amount)).
    rust / soot / chips are scaled by wear."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = spec
    base = srgb(col) if isinstance(col, str) else tuple(col)
    if emit:
        for k in ('Emission Color', 'Emission'):
            if k in b.inputs:
                b.inputs[k].default_value = base + (1,)
        if 'Emission Strength' in b.inputs:
            b.inputs['Emission Strength'].default_value = emit
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
        m.shadow_method = 'NONE'
        m.show_transparent_back = False
    tc = _n(nt, 'ShaderNodeTexCoord')
    pos = tc.outputs['Object']
    sp = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(pos, sp.inputs[0])
    out = _n(nt, 'ShaderNodeRGB')
    out.outputs[0].default_value = base + (1,)
    out = out.outputs[0]
    if facet:
        at = _n(nt, 'ShaderNodeAttribute', attribute_name='fv')
        out = _mix(nt, out, _ramp(nt, at.outputs['Fac'], [(0.0, 1 - facet), (1.0, 1 + facet)]))
    if blot:
        for s_, amt in ((0.45, 1.0), (2.3, 0.6)):
            no = _n(nt, 'ShaderNodeTexNoise')
            no.inputs['Scale'].default_value = s_
            no.inputs['Detail'].default_value = 3.0
            nt.links.new(pos, no.inputs['Vector'])
            out = _mix(nt, out, _ramp(nt, no.outputs['Fac'], [(0.35, 1 - blot * amt), (0.65, 1 + blot * amt * 0.5)]))
    uv = None
    if plates or planks or grain:
        # pick the plane from the face normal: tops (x, y), sides (x, z), ends (y, z)
        ab = _n(nt, 'ShaderNodeVectorMath', operation='ABSOLUTE')
        nt.links.new(tc.outputs['Normal'], ab.inputs[0])
        sn = _n(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(ab.outputs[0], sn.inputs[0])
        is_z = _math(nt, 'GREATER_THAN', sn.outputs['Z'], 0.7)
        is_y = _math(nt, 'GREATER_THAN', sn.outputs['Y'], sn.outputs['X'])
        X, Y, Z = sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z']
        side = _mix(nt, _xyz(nt, Y, Z), _xyz(nt, X, Z), is_y, 'MIX')
        uv = _mix(nt, side, _xyz(nt, X, Y), is_z, 'MIX')
        if vertical:
            s2 = _n(nt, 'ShaderNodeSeparateXYZ')
            nt.links.new(uv, s2.inputs[0])
            uv = _xyz(nt, s2.outputs['Y'], s2.outputs['X'])
    if plates or planks:
        ln, ht, seam = plates if plates else (planks[1], planks[0], 0.012)
        br = _n(nt, 'ShaderNodeTexBrick')
        br.offset = 0.5 if plates else 0.37
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = seam
        br.inputs['Mortar Smooth'].default_value = 0.0
        br.inputs['Bias'].default_value = 0.0
        br.inputs['Brick Width'].default_value = ln
        br.inputs['Row Height'].default_value = ht
        k = 0.035 if plates else 0.07
        br.inputs['Color1'].default_value = (1 + k, 1 + k, 1 + k, 1)
        br.inputs['Color2'].default_value = (1 - k, 1 - k, 1 - k, 1)
        d = 0.74 if plates else 0.55
        br.inputs['Mortar'].default_value = (d, d, d, 1)
        nt.links.new(uv, br.inputs['Vector'])
        out = _mix(nt, out, br.outputs['Color'])
        if rivets:
            rs, rr, inset = rivets
            s3 = _n(nt, 'ShaderNodeSeparateXYZ')
            nt.links.new(uv, s3.inputs[0])
            du = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _math(nt, 'FRACT', _math(nt, 'DIVIDE', s3.outputs['X'], rs)), 0.5), rs)
            fv_ = _math(nt, 'SUBTRACT', _math(nt, 'FRACT', _math(nt, 'ADD', _math(nt, 'DIVIDE', s3.outputs['Y'], ht), 0.5)), 0.5)
            dv = _math(nt, 'SUBTRACT', _math(nt, 'ABSOLUTE', _math(nt, 'MULTIPLY', fv_, ht)), inset)
            ln_ = _n(nt, 'ShaderNodeVectorMath', operation='LENGTH')
            nt.links.new(_xyz(nt, du, dv), ln_.inputs[0])
            out = _mix(nt, out, _ramp(nt, ln_.outputs['Value'], [(rr * 0.7, 0.66), (rr, 1.0)]))
    if grain:
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.9, 22.0, 1.0)
        nt.links.new(uv, mp.inputs['Vector'])
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.6
        no.inputs['Detail'].default_value = 2.0
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        out = _mix(nt, out, _ramp(nt, no.outputs['Fac'], [(0.3, 1 - grain), (0.5, 1.0), (0.7, 1 + grain * 0.4)]))

    def streaks(amount, colhex, scale, lo, hi, zs=0.22):
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale * zs)
        nt.links.new(pos, mp.inputs['Vector'])
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = 4.0
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        f = _ramp(nt, no.outputs['Fac'], [(lo, 0.0), (hi, min(1.0, amount))])
        return _mix(nt, out, srgb(colhex), f, 'MIX')

    if chips * wear > 0.01:
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 3.3
        no.inputs['Detail'].default_value = 7.0
        no.inputs['Roughness'].default_value = 0.65
        nt.links.new(pos, no.inputs['Vector'])
        t = 0.74 - 0.14 * min(1.0, chips * wear)
        f = _ramp(nt, no.outputs['Fac'], [(t, 0.0), (t + 0.012, 1.0)])
        out = _mix(nt, out, srgb(chip_col), f, 'MIX')
    if rust * wear > 0.01:
        out = streaks(rust * wear, rust_col, 1.7, 0.56, 0.74)
    if soot * wear > 0.01:
        out = streaks(soot * wear, '#1a1817', 1.1, 0.52, 0.76, zs=0.3)
    if grime:
        z0, z1, amt = grime
        mr = _n(nt, 'ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = z0, z1
        nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
        out = _mix(nt, out, _ramp(nt, mr.outputs[0], [(0.0, 1 - amt), (1.0, 1.0)]))
    nt.links.new(out, b.inputs['Base Color'])
    return m


def glow(name, col, s=2.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(col) + (1,)
    e.inputs['Strength'].default_value = s
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    m.shadow_method = 'NONE'
    return m


# the palette: key -> vmat arguments. A vehicle may override any colour or argument (see Mats).
PLATE_SHIP = dict(plates=(7.3, 1.45, 0.035), rivets=(0.36, 0.045, 0.11))
PLATE_SM = dict(plates=(2.4, 0.9, 0.014), rivets=(0.16, 0.022, 0.05))
PLATE_XS = dict(plates=(1.2, 0.6, 0.008), rivets=(0.09, 0.012, 0.028))
SPECS = {
    'hull_white': dict(col='#ebe5d3', rust=0.32, soot=0.12, chips=0.25, chip_col='#8f8576', grime=(0.0, 1.6, 0.14), **PLATE_SHIP),
    'hull_grey': dict(col='#8b8d8a', rust=0.3, soot=0.2, chips=0.25, grime=(0.0, 1.6, 0.14), **PLATE_SHIP),
    'hull_black': dict(col='#2c2b2c', rust=0.35, chips=0.3, chip_col='#6a4434', rough=0.6, spec=0.2, **PLATE_SHIP),
    'hull_blue': dict(col='#2f3a4c', rust=0.3, chips=0.25, chip_col='#6a4434', rough=0.6, spec=0.2, plates=(12.0, 2.6, 0.03)),
    'antifoul': dict(col='#8c3b30', rust=0.2, chips=0.3, chip_col='#5d2a22', blot=0.12, plates=(7.3, 1.45, 0.03)),
    'boot_black': dict(col='#222224', blot=0.1),
    'white': dict(col='#ece7d8', rust=0.22, soot=0.1, chips=0.2, chip_col='#8f8576', **PLATE_SM),
    'buff': dict(col='#c8a25a', rust=0.22, soot=0.2, chips=0.25, chip_col='#8a6c3a', **PLATE_SM),
    'buff_dk': dict(col='#ad8846', rust=0.2, soot=0.25, chips=0.2, **PLATE_SM),
    'grey': dict(col='#8f918d', rust=0.25, soot=0.2, chips=0.25, **PLATE_SM),
    'grey_dk': dict(col='#62666a', rust=0.3, soot=0.2, chips=0.3, **PLATE_SM),
    'deck': dict(col='#b59d78', planks=(0.16, 5.5), grain=0.1, blot=0.1, soot=0.15, rough=0.9),
    'deck_steel': dict(col='#7a5a4a', blot=0.14, rust=0.3, plates=(6.0, 3.0, 0.03)),
    'wood': dict(col='#6e4d33', planks=(0.16, 3.2), grain=0.16, blot=0.12, soot=0.2, chips=0.2, chip_col='#93795a'),
    'wood_v': dict(col='#6e4d33', planks=(0.13, 2.6), vertical=True, grain=0.16, blot=0.12, soot=0.25, chips=0.2, chip_col='#93795a'),
    'wood_lt': dict(col='#a9865a', planks=(0.14, 2.8), grain=0.15, blot=0.1),
    'wood_red': dict(col='#7d3a28', planks=(0.13, 2.6), vertical=True, grain=0.14, blot=0.12, soot=0.3, chips=0.35, chip_col='#8d7358'),
    'wood_green': dict(col='#33503e', planks=(0.13, 2.6), vertical=True, grain=0.12, blot=0.12, soot=0.3, chips=0.3, chip_col='#8d7358'),
    'wood_grey': dict(col='#70736f', planks=(0.13, 2.6), vertical=True, grain=0.12, blot=0.12, soot=0.3, chips=0.3, chip_col='#8d7358'),
    'mahog': dict(col='#6a3423', planks=(0.12, 2.5), grain=0.14, rough=0.5, spec=0.3),
    'iron': dict(col='#252525', rough=0.45, spec=0.35, rust=0.3, chips=0.2, chip_col='#5a3a2a', blot=0.1, **PLATE_XS),
    'iron_plain': dict(col='#2a2a2a', rough=0.45, spec=0.35, rust=0.25, blot=0.1),
    'iron2': dict(col='#42403d', rough=0.5, spec=0.3, rust=0.4, blot=0.12),
    'steel': dict(col='#77746d', rough=0.35, spec=0.5, rust=0.2, blot=0.06),
    'boiler': dict(col='#222323', rough=0.38, spec=0.4, soot=0.2, rust=0.12, blot=0.08, plates=(1.25, 30.0, 0.012)),
    'soot': dict(col='#191817', rough=0.9, blot=0.12, facet=0.08),
    'rust': dict(col='#7a3f26', rough=0.8, blot=0.2, soot=0.3),
    'red': dict(col='#98372a', rust=0.2, soot=0.3, chips=0.3, chip_col='#3c2a26'),
    'gun': dict(col='#33363a', rough=0.4, spec=0.4, blot=0.05),
    'brass': dict(col='#b08d3f', rough=0.3, spec=0.6, blot=0.05),
    'gold': dict(col='#c9a23e', rough=0.35, spec=0.5, blot=0.04),
    'glass': dict(col='#1a2226', rough=0.15, spec=0.8, blot=0.0, facet=0.0),
    'dark': dict(col='#161514', blot=0.0, facet=0.0),
    'canvas': dict(col='#b9a87e', blot=0.12, soot=0.25, rough=0.95, facet=0.08),
    'canvas_wt': dict(col='#e4dcc6', blot=0.1, soot=0.15, rough=0.95, facet=0.07),
    'olive': dict(col='#5a583c', rust=0.2, chips=0.3, chip_col='#2e2c26', soot=0.3, blot=0.1),
    'rubber': dict(col='#252423', rough=0.9, blot=0.1),
    'tyre_wt': dict(col='#b7b0a2', rough=0.9, blot=0.12),
    'linen': dict(col='#e7dcb4', rough=0.7, spec=0.2, blot=0.05, facet=0.05, soot=0.08),
    'jn_metal': dict(col='#6f7e8a', rough=0.5, spec=0.3, chips=0.2, soot=0.2, plates=(0.7, 0.5, 0.008)),
    'jn_strut': dict(col='#6d7d8c', rough=0.6, blot=0.05),
    'prop': dict(col='#5a3220', rough=0.35, spec=0.4, grain=0.12),
    'earth': dict(col='#9a5236', blot=0.18, facet=0.16, rough=0.95),
    'earth2': dict(col='#b0714a', blot=0.18, facet=0.16, rough=0.95),
    'coal': dict(col='#151515', rough=0.6, spec=0.3, blot=0.2, facet=0.3),
    'concrete': dict(col='#b8b1a1', blot=0.1, soot=0.2, rough=0.95, plates=(6.0, 3.0, 0.02)),
    'tie': dict(col='#4a3528', grain=0.15, blot=0.14),
    'ballast': dict(col='#8b7865', blot=0.14, facet=0.12),
    'mule_grey': dict(col='#70777a', rust=0.25, chips=0.25, soot=0.2, **PLATE_XS),
    'rope': dict(col='#9c8a62', blot=0.1),
    'wire': dict(col='#2f2d2b', blot=0.0, facet=0.0),
    'fl_red': dict(col='#b32a2c', blot=0.03, facet=0.03, rough=0.9),
    'fl_white': dict(col='#f1ede2', blot=0.03, facet=0.03, rough=0.9),
    'fl_blue': dict(col='#27356b', blot=0.03, facet=0.03, rough=0.9),
    'crew_white': dict(col='#eee9dc', blot=0.04),
    'crew_skin': dict(col='#b68863', blot=0.04),
    'crew_dark': dict(col='#27324a', blot=0.04),
    'water': dict(col='#4f7a86', rough=0.25, spec=0.5, blot=0.05, facet=0.04),
    'smoke': dict(col='#4a4541', alpha=0.72, emit=0.12, rough=1.0, blot=0.1, facet=0.08),
    'steam': dict(col='#e6ded2', alpha=0.6, emit=0.3, rough=1.0, blot=0.05, facet=0.05),
    'lamp': 'glow:#fff1c8:3.0',
    'beam': 'glow:#fff6dc:9.0',
    'ember': 'glow:#ff8a3a:4.0',
}
CONTAINER_COLS = ['#a8402f', '#2f5a7a', '#d8cfb8', '#4a6a3a', '#8a5a2a', '#5e6a72', '#b8862e', '#7a2f2a', '#3f4f6a']
for _i, _c in enumerate(CONTAINER_COLS):
    SPECS['cont%d' % _i] = dict(col=_c, rust=0.3, chips=0.25, chip_col='#5a4034', plates=(0.28, 40.0, 0.02), vertical=True)


class Mats:
    """the materials of one vehicle: M('hull') makes 'vk_<name>_hull' on first use. over = {key: '#hex' | {vmat args}
    | 'other_key'} overrides or aliases a key; wear 0..1 scales rust, soot and chipped paint."""

    def __init__(self, name, wear=0.5, over=None):
        self.name, self.wear, self.over, self.m = name, wear, dict(over or {}), {}

    def __call__(self, key):
        if key in self.m:
            return self.m[key]
        o = self.over.get(key)
        if isinstance(o, str) and not o.startswith('#'):          # an alias
            self.m[key] = self(o)
            return self.m[key]
        spec = SPECS.get(key, {'col': '#808080'})
        if isinstance(spec, str):
            _, c, s = spec.split(':')
            if isinstance(o, str):
                c = o
            mt = glow('vk_%s_%s' % (self.name, key), c, float(s))
        else:
            spec = dict(spec)
            if isinstance(o, str):
                spec['col'] = o
            elif isinstance(o, dict):
                spec.update(o)
            mt = vmat('vk_%s_%s' % (self.name, key), wear=self.wear * 2.0, **spec)
        self.m[key] = mt
        return mt


# ================================================================== geometry: one Part = one object, many materials
class Part:
    def __init__(self, name, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
        self.name, self.mats, self.parent, self.loc, self.rot = name, mats, parent, loc, rot
        self.bm = bmesh.new()
        self.fv = self.bm.loops.layers.color.new('fv')
        self.keys = []
        self.M = Matrix.Identity(4)
        self.rnd = random.Random(zlib.crc32(name.encode()))
        self.ob = None

    # ---- plumbing
    def _mi(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def _add(self, verts, faces, key):
        M = self.M
        bv = [self.bm.verts.new(M @ Vector(v)) for v in verts]
        mi = self._mi(key)
        for f in faces:
            try:
                bf = self.bm.faces.new([bv[i] for i in f])
            except ValueError:
                continue
            bf.material_index = mi
            g = self.rnd.random()
            for lp in bf.loops:
                lp[self.fv] = (g, g, g, 1.0)

    class _At:
        def __init__(self, p, m):
            self.p, self.m = p, m

        def __enter__(self):
            self.old = self.p.M
            self.p.M = self.old @ self.m

        def __exit__(self, *a):
            self.p.M = self.old

    def at(self, loc=(0, 0, 0), rot=None, scale=None):
        """with P.at(loc, rot, scale): ... builds in a moved / turned / mirrored frame (scale (1, -1, 1) mirrors)"""
        m = Matrix.Translation(Vector(loc)) @ _rot(rot)
        if scale:
            m = m @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        return Part._At(self, m)

    # ---- primitives
    def box(self, c, s, key, rot=None):
        x, y, z = (v / 2 for v in s)
        Rm = _rot(rot)
        c = Vector(c)
        vs = [c + Rm @ Vector(p) for p in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]
        self._add(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], key)

    def bar(self, a, b, key):
        """an axis-aligned box from corner a to corner b"""
        self.box([(p + q) / 2 for p, q in zip(a, b)], [abs(q - p) for p, q in zip(a, b)], key)

    def loft(self, rings, key, cap0=True, cap1=True, key_cap=None):
        n = len(rings[0])
        vs = [p for r in rings for p in r]
        fs = []
        for i in range(len(rings) - 1):
            for j in range(n):
                k = (j + 1) % n
                fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        self._add(vs, fs, key)
        if cap0:
            self._add(rings[0], [tuple(range(n))[::-1]], key_cap or key)
        if cap1:
            self._add(rings[-1], [tuple(range(n))], key_cap or key)

    def cyl(self, p0, p1, r, key, n=12, r2=None, caps=True, key_cap=None, oval=1.0, phase=None):
        """a prism between two points (r at p0, r2 at p1); oval squeezes the second cross axis"""
        p0, p1 = Vector(p0), Vector(p1)
        x, y = _frame(p1 - p0)
        ph = PI / n if phase is None else phase
        r2 = r if r2 is None else r2
        ring = lambda c, rr: [c + rr * (math.cos(ph + 2 * PI * i / n) * x + oval * math.sin(ph + 2 * PI * i / n) * y) for i in range(n)]
        self.loft([ring(p0, r), ring(p1, r2)], key, caps, caps, key_cap)

    def tube(self, pts, r, key, n=8, caps=True):
        """a bent pipe through pts (each ring is set square to the local direction)"""
        pts = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            x, y = _frame(d)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([p + rr * (math.cos(2 * PI * k / n) * x + math.sin(2 * PI * k / n) * y) for k in range(n)])
        self.loft(rings, key, caps, caps)

    def rod(self, p0, p1, w, key, n=4):
        self.cyl(p0, p1, w / 2, key, n=n, caps=False)

    def prism(self, outline, key, plane='xz', a=-0.5, b=0.5, key_cap=None):
        """an extruded outline [(u, v)]: plane 'xz' from y a..b, 'xy' from z a..b, 'yz' from x a..b"""
        mk = {'xz': lambda u, v, w: (u, w, v), 'xy': lambda u, v, w: (u, v, w), 'yz': lambda u, v, w: (w, u, v)}[plane]
        self.loft([[mk(u, v, a) for u, v in outline], [mk(u, v, b) for u, v in outline]], key, True, True, key_cap)

    def face(self, pts, key):
        self._add(pts, [tuple(range(len(pts)))], key)

    def disc(self, c, r, normal, key, n=8, oval=1.0):
        c = Vector(c)
        x, y = _frame(Vector(normal))
        self.face([c + r * (math.cos(2 * PI * i / n + PI / n) * x + oval * math.sin(2 * PI * i / n + PI / n) * y) for i in range(n)], key)

    def ico(self, c, r, key, sq=(1, 1, 1), sub=1, rot=None):
        M = self.M @ Matrix.Translation(Vector(c)) @ _rot(rot) @ Matrix.Diagonal((r * sq[0], r * sq[1], r * sq[2], 1.0))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=M)
        mi = self._mi(key)
        for f in {f for v in res['verts'] for f in v.link_faces}:
            f.material_index = mi
            g = self.rnd.random()
            for lp in f.loops:
                lp[self.fv] = (g, g, g, 1.0)

    def rivets(self, p0, p1, key, every=0.12, size=0.035, out=(0, 0, 1)):
        """a row of raised rivet heads from p0 to p1"""
        p0, p1 = Vector(p0), Vector(p1)
        n = max(1, int((p1 - p0).length / every))
        o = Vector(out).normalized() * size * 0.3
        for i in range(n + 1):
            c = p0 + (p1 - p0) * (i / n) + o
            self.box(c, (size, size, size), key)

    def ring(self, c, axis, r, w, key, n=12, t=None):
        """a band (a short fat cylinder) round an axis: boiler bands, funnel ribs, tyres"""
        c, a = Vector(c), Vector(axis).normalized()
        self.cyl(c - a * w / 2, c + a * w / 2, r, key, n=n)

    def wheel(self, c, r, w, key, key_hub=None, spokes=0, n=16, key_tyre=None, tyre=0.0, axis=(0, 1, 0), boss=None):
        """a wheel on an axle along `axis`: tyre ring, a recessed web or spokes, a hub"""
        c, a = Vector(c), Vector(axis).normalized()
        x, y = _frame(a)
        kt = key_tyre or key
        if spokes:
            rin = r - max(tyre, r * 0.12)
            ring = lambda rr, off: [c + a * off + rr * (math.cos(2 * PI * i / n) * x + math.sin(2 * PI * i / n) * y) for i in range(n)]
            ro, ri, f0, f1 = ring(r, -w / 2), ring(rin, -w / 2), ring(r, w / 2), ring(rin, w / 2)
            vs = ro + ri + f0 + f1
            fs = []
            for i in range(n):
                k = (i + 1) % n
                fs += [(i, k, 2 * n + k, 2 * n + i), (n + k, n + i, 3 * n + i, 3 * n + k), (i, n + i, n + k, k), (2 * n + i, 2 * n + k, 3 * n + k, 3 * n + i)]
            self._add(vs, fs, kt)
            for i in range(spokes):
                ang = 2 * PI * (i + 0.5) / spokes
                d = math.cos(ang) * x + math.sin(ang) * y
                self.cyl(c + d * r * 0.12, c + d * (rin + 0.01), w * 0.2, key_hub or key, n=4, caps=False, oval=1.6)
            self.cyl(c - a * (boss or w * 0.7), c + a * (boss or w * 0.7), r * 0.2, key_hub or key, n=8)
        else:
            self.cyl(c - a * w / 2, c + a * w / 2, r, kt, n=n)
            self.cyl(c - a * (w / 2 + 0.012), c + a * (w / 2 + 0.012), r * 0.8, key_hub or key, n=n)
            self.cyl(c - a * (boss or w * 0.75), c + a * (boss or w * 0.75), r * 0.22, key_hub or key, n=8)

    # ---- done
    def finish(self, smooth=False):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for k in self.keys:
            me.materials.append(self.mats(k))
        ob = _link(bpy.data.objects.new(self.name, me))
        ob.parent = self.parent
        ob.location, ob.rotation_euler = self.loc, self.rot
        self.ob = ob
        return ob


def label(name, body, parent, loc, size, mat, rot=(PI / 2, 0, 0), font='C:/Windows/Fonts/georgiab.ttf', align='CENTER'):
    """lettering as a thin font object (rot (pi/2, 0, 0) faces -Y; (pi/2, 0, pi) faces +Y)"""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.align_x, cu.align_y = align, 'CENTER'
    cu.size = size
    cu.extrude = 0.004
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = _link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(mat)
    ob.parent = parent
    ob.location, ob.rotation_euler = loc, rot
    return ob


def both_sides(name, body, parent, x, y, z, size, mat, **kw):
    """the same lettering on the port (+Y) and starboard (-Y) faces"""
    return [label(name + '_p', body, parent, (x, y, z), size, mat, rot=(PI / 2, 0, PI), **kw),
            label(name + '_s', body, parent, (x, -y, z), size, mat, rot=(PI / 2, 0, 0), **kw)]


def _root(name, loc, yaw, kind, mats):
    e = empty(name, loc, rot=(0, 0, yaw))
    e.empty_display_size = 2.0
    e['vk_kind'] = kind
    return e


def info(root):
    """the handles dict stored on a root (points are in the root's space)"""
    return json.loads(root['vk'])


def instance(root, name, loc=(0, 0, 0), yaw=0.0, skip=()):
    """a light copy of a whole vehicle: every object is duplicated but shares its mesh and materials (16 ships cost the
    memory of one). skip: name fragments of children to leave out (e.g. ('smoke', 'flag'))."""
    mapping = {}

    def cp(ob, par):
        if par is not None and any(s in ob.name for s in skip):
            return
        d = ob.copy()
        d.name = ob.name.replace(root.name, name, 1) if ob.name.startswith(root.name) else name + '_' + ob.name
        _link(d)
        d.parent = par
        mapping[ob.name] = d.name
        for ch in ob.children:
            cp(ch, d)
        return d

    r = cp(root, None)
    r.location, r.rotation_euler = loc, (0, 0, yaw)
    # the handles that are object names must point at the copies
    vk = info(root)
    for k, v in vk.items():
        if isinstance(v, str) and v in mapping:
            vk[k] = mapping[v]
        elif isinstance(v, list) and v and isinstance(v[0], str):
            vk[k] = [mapping.get(x, x) for x in v]
    r['vk'] = json.dumps(vk)
    return r


def own_materials(root):
    """give an instance its own material copies (for a recolour); returns {old name: new material}"""
    done = {}
    for ob in [root] + list(root.children_recursive):
        for s in ob.material_slots:
            if s.material:
                if s.material.name not in done:
                    done[s.material.name] = s.material.copy()
                s.link = 'OBJECT'
                s.material = done[s.material.name]
    return done


def world_pt(root, p):
    bpy.context.view_layer.update()
    return root.matrix_world @ Vector(p)


def key(ob, path, frame, value=None, index=-1, interp='LINEAR'):
    if value is not None:
        setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame, index=index)


# ================================================================== shared fittings
def flag(name, mats, parent, hoist_top, width=3.0, kind='us', fly=(-1.0, 0.0), wave=0.12, animate=True, stars=46):
    """a flag whose upper hoist corner is at hoist_top; it flies toward `fly` (x, y). kind: 'us', 'jack' (the blue
    union jack of stars), 'panama', 'red' (a plain signal flag), 'white'. animate adds a Wave modifier (it moves by
    itself with the frame number)."""
    hgt = width / (1.9 if kind == 'us' else 1.5)
    P = Part(name, mats, parent, hoist_top, (0, 0, math.atan2(fly[1], fly[0])))
    nx, ny = 20, 13
    pt = lambda u, v: Vector((u * width, wave * width * 0.5 * math.sin(u * 7.0 + v * 1.3) * (0.25 + u), -v * hgt - 0.10 * width * u * u))

    def colour(u, v):
        if kind == 'us':
            if u < 0.4 and v < 7 / 13:
                return 'fl_blue'
            return 'fl_red' if int(v * 13) % 2 == 0 else 'fl_white'
        if kind == 'jack':
            return 'fl_blue'
        if kind == 'panama':
            q = (u >= 0.5, v >= 0.5)
            return {(False, False): 'fl_white', (True, False): 'fl_red', (False, True): 'fl_blue', (True, True): 'fl_white'}[q]
        return 'fl_red' if kind == 'red' else 'fl_white'

    for i in range(nx):
        for j in range(ny):
            u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny
            P.face([pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)], colour((u0 + u1) / 2, (v0 + v1) / 2))
    star = []
    if kind in ('us', 'jack'):
        cw, ch = (0.4, 7 / 13) if kind == 'us' else (1.0, 1.0)
        rows = [8, 7, 8, 7, 8, 8] if stars == 46 else ([8, 7, 8, 7, 8, 7] if stars == 45 else [6, 5, 6, 5, 6, 5, 6, 5, 6])
        for r_, cnt in enumerate(rows):
            for c_ in range(cnt):
                star.append(((c_ + 0.5 + (0.5 if cnt < max(rows) else 0)) / (max(rows) + 0.0) * cw * 0.98 + 0.004, (r_ + 0.5) / len(rows) * ch))
    elif kind == 'panama':
        star = [(0.25, 0.25), (0.75, 0.75)]
    for u, v in star:
        s = (0.011 if kind != 'panama' else 0.06) * width
        c = pt(u, v)
        k = 'fl_white' if kind != 'panama' else ('fl_blue' if u < 0.5 else 'fl_red')
        for dy in (0.012, -0.012):
            P.face([c + Vector((-s, dy, -s)), c + Vector((s, dy, -s)), c + Vector((s, dy, s)), c + Vector((-s, dy, s))], k)
    ob = P.finish()
    if animate:
        vg = ob.vertex_groups.new(name='w')
        for v in ob.data.vertices:
            vg.add([v.index], min(1.0, max(0.0, v.co.x / width)), 'REPLACE')
        md = ob.modifiers.new('wave', 'WAVE')
        md.use_x, md.use_y, md.use_normal = True, False, False
        md.height, md.width, md.narrowness, md.speed = 0.035 * width, 0.5 * width, 2.2 / width, 0.11 * width
        md.vertex_group = 'w'
        md.time_offset = -200
    return ob


SOFT_COLS = {'smoke': '#3b3c40', 'steam': '#ecebe4', 'dust': '#b79c78'}
_SOFT = {}


def soft_mat(key_='smoke'):
    """smoke, steam and dust are SOFT camera-facing cards (never faceted balls): a radial alpha with a torn noisy edge,
    scaled by the object's colour alpha (so a set can fade single puffs)."""
    try:
        if key_ in _SOFT and _SOFT[key_].name in bpy.data.materials:
            return _SOFT[key_]
    except ReferenceError:                                  # the cached material was purged (the turntable does that)
        pass
    m = bpy.data.materials.new('vk_soft_' + key_)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    out = [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0]
    uv = _n(nt, 'ShaderNodeTexCoord')
    sub = _n(nt, 'ShaderNodeVectorMath', operation='SUBTRACT')
    nt.links.new(uv.outputs['UV'], sub.inputs[0])
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    ln = _n(nt, 'ShaderNodeVectorMath', operation='LENGTH')
    nt.links.new(sub.outputs[0], ln.inputs[0])
    oi = _n(nt, 'ShaderNodeObjectInfo')
    off = _n(nt, 'ShaderNodeVectorMath', operation='ADD')
    nt.links.new(uv.outputs['UV'], off.inputs[0])
    nt.links.new(oi.outputs['Location'], off.inputs[1])
    nz = _n(nt, 'ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.2
    nz.inputs['Detail'].default_value = 3.0
    nt.links.new(off.outputs[0], nz.inputs['Vector'])
    f = _math(nt, 'MULTIPLY_ADD', nz.outputs['Fac'], 0.34, ln.outputs['Value'])
    a = _ramp(nt, f, [(0.24, (1.0,) * 3), (0.42, (0.55,) * 3), (0.62, (0.0,) * 3)])
    a = _math(nt, 'MULTIPLY', a, oi.outputs['Alpha'])
    col = srgb(SOFT_COLS.get(key_, key_))
    # a lighter top and a darker belly, so a puff has a little form without facets
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(uv.outputs['UV'], sep.inputs[0])
    shade = _ramp(nt, sep.outputs['Y'], [(0.2, tuple(c * 0.72 for c in col)), (0.8, tuple(min(1.0, c * 1.25 + 0.02) for c in col))])
    em = _n(nt, 'ShaderNodeEmission')
    nt.links.new(shade, em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.35
    df = _n(nt, 'ShaderNodeBsdfDiffuse')
    nt.links.new(shade, df.inputs['Color'])
    sh = _n(nt, 'ShaderNodeAddShader')
    nt.links.new(df.outputs[0], sh.inputs[0])
    nt.links.new(em.outputs[0], sh.inputs[1])
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mx = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(a, mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(sh.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = True     # sorted blending, no depth write: coplanar cards must not z-fight
    m.use_backface_culling = False
    _SOFT[key_] = m
    return m


def soft_puffs(name, parent, puffs, key_='smoke'):
    """puffs = [(centre, radius, alpha)] in the parent's space -> an empty `name` with one camera-facing soft card per
    puff (objects `name_NN`). They track the scene camera; if the camera is made later, call face_camera(cam)."""
    e = empty(name, (0, 0, 0), parent)
    e['vk_soft'] = 1
    m = soft_mat(key_)
    cam = bpy.context.scene.camera
    for i, (c, r, al) in enumerate(puffs):
        me = bpy.data.meshes.new('%s_%02d' % (name, i))
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for j, l in enumerate(me.loops):
            ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        me.materials.append(m)
        ob = _link(bpy.data.objects.new('%s_%02d' % (name, i), me))
        ob.parent = e
        ob.location = c
        ob.scale = (r * 1.25, r, r)
        ob.color = (1, 1, 1, al)
        ob.visible_shadow = False
        ob['vk_card'] = 1
        k = ob.constraints.new('TRACK_TO')
        k.target, k.track_axis, k.up_axis = cam, 'TRACK_Z', 'UP_Y'
    return e


def face_camera(cam=None):
    """point every soft card (smoke, steam) at `cam` (default: the scene camera). Call after the camera exists."""
    cam = cam or bpy.context.scene.camera
    for ob in bpy.data.objects:
        if ob.get('vk_card'):
            for k in ob.constraints:
                if k.type == 'TRACK_TO':
                    k.target = cam


def _puff_line(rp, p0, w, length, rise, r0, r1, n, spread):
    side = Vector((-w.y, w.x, 0))
    out = []
    for i in range(n):
        t = max(0.0, (i + rp.uniform(-0.3, 0.3)) / n)
        c = Vector(p0) + w * length * t ** 1.25 + Vector((0, 0, length * rise * t ** 0.7 + r0 * 0.6)) + side * rp.uniform(-1, 1) * spread * t
        r = (r0 + (r1 - r0) * t ** 0.8) * rp.uniform(0.85, 1.15) * 1.45
        out.append((tuple(c), r, 0.85 - 0.5 * t))
    return out


def plume(name, mats, parent, p0, wind=(-1.0, 0.2), length=40.0, r0=1.0, r1=6.0, rise=0.35, n=14, key_='smoke', seed=1):
    """a soft smoke plume (an empty with camera-facing cards: hide it or key it): puffs from p0 leaning downwind and rising"""
    rp = random.Random(seed)
    w = Vector((wind[0], wind[1], 0)).normalized()
    return soft_puffs(name, parent, _puff_line(rp, p0, w, length, rise, r0, r1, n + 4, r1 * 0.35), key_)


def figure(P, foot, h=1.72, top='crew_white', legs='crew_white', hat='crew_white', seated=False, yaw=0.0, arm=None):
    """a faceted far-figure (crew fleck) for launches and decks; cards replace it in close shots"""
    with P.at(foot, (0, 0, yaw)):
        k = h / 1.72
        z = 0.0
        if seated:
            P.box((0.18 * k, 0, 0.5 * k), (0.5 * k, 0.34 * k, 0.16 * k), legs)
            P.box((0.4 * k, 0, 0.26 * k), (0.14 * k, 0.32 * k, 0.5 * k), legs)
            z = 0.5 * k
        else:
            for s in (-1, 1):
                P.box((0, s * 0.09 * k, 0.42 * k), (0.15 * k, 0.14 * k, 0.84 * k), legs)
            z = 0.84 * k
        P.prism([(-0.13 * k, z), (0.13 * k, z), (0.16 * k, z + 0.56 * k), (-0.15 * k, z + 0.56 * k)], top, 'xz', -0.2 * k, 0.2 * k)
        for s in (-1, 1):
            a = arm if (arm is not None and s == 1) else 0.15
            P.cyl((0, s * 0.24 * k, z + 0.52 * k), (0.5 * k * math.sin(a), s * 0.27 * k, z + 0.52 * k - 0.5 * k * math.cos(a)), 0.05 * k, top, n=4)
        P.cyl((0, 0, z + 0.58 * k), (0, 0, z + 0.80 * k), 0.095 * k, 'crew_skin', n=6)
        P.cyl((0, 0, z + 0.76 * k), (0, 0, z + 0.84 * k), 0.13 * k, hat, n=8, r2=0.10 * k)


SPECS['crew_khaki'] = dict(col='#a39164', blot=0.04)
SPECS['beamvol'] = dict(col='#fff3d0', alpha=0.07, emit=3.0, blot=0.0, facet=0.0)


# ================================================================== ships: the hull and the fittings
def LV(z, b=1.0, xb=0.0, xs=0.0, pb=2.0, qb=1.0, ps=2.0, qs=1.0, tw=0.0):
    """one waterline of a hull: z (x draught below 0, x freeboard above), breadth factor, bow / stern end offsets (m,
    + = forward), end shapes (f = (1 - u^p)^(1/q): q 1 pointed, q 2 round), tw = least stern breadth (a transom)"""
    return dict(z=z, b=b, xb=xb, xs=xs, pb=pb, qb=qb, ps=ps, qs=qs, tw=tw)


class Hull:
    """an analytic hull: length L, beam B, freeboard D, draught T, a list of waterlines (keel first). eb / es = the
    lengths of the bow entrance and the stern run as fractions of L; sheer = (rise at the bow, rise at the stern)."""

    def __init__(self, L, B, D, T, levels, eb=0.34, es=0.28, sheer=(0.0, 0.0), n=30):
        self.L, self.B, self.D, self.T, self.lv, self.eb, self.es, self.sheer, self.n = L, B, D, T, levels, eb, es, sheer, n
        self.top = len(levels) - 1

    def zk(self, k, t):
        zf = self.lv[k]['z']
        if zf <= 0:
            return zf * self.T
        sh = self.sheer[0] * max(0.0, (t - 0.5) * 2) ** 2 + self.sheer[1] * max(0.0, (0.5 - t) * 2) ** 2
        return zf * (self.D + sh)

    def fk(self, k, t):
        l = self.lv[k]
        if t > 1 - self.eb:
            u = min(1.0, (t - (1 - self.eb)) / self.eb)
            return max(0.0, 1 - u ** l['pb']) ** (1 / l['qb'])
        if t < self.es:
            u = min(1.0, (self.es - t) / self.es)
            return max(l['tw'], max(0.0, 1 - u ** l['ps']) ** (1 / l['qs']))
        return 1.0

    def ends(self, k):
        return -self.L / 2 + self.lv[k]['xs'], self.L / 2 + self.lv[k]['xb']

    def pt(self, k, t, s=1):
        x0, x1 = self.ends(k)
        return Vector((x0 + (x1 - x0) * t, s * self.B / 2 * self.lv[k]['b'] * self.fk(k, t), self.zk(k, t)))

    def t_at(self, k, x):
        x0, x1 = self.ends(k)
        return min(1.0, max(0.0, (x - x0) / (x1 - x0)))

    def y_at(self, k, x):
        return self.B / 2 * self.lv[k]['b'] * self.fk(k, self.t_at(k, x))

    def half(self, x):
        """half-breadth of the deck edge at x"""
        return self.y_at(self.top, x)

    def deck_z(self, x):
        return self.zk(self.top, self.t_at(self.top, x))

    def side(self, x, z):
        """the hull side's y at (x, z)"""
        t0 = self.t_at(self.top, x)
        for k in range(self.top):
            z0, z1 = self.zk(k, t0), self.zk(k + 1, t0)
            if z0 <= z <= z1:
                a = (z - z0) / max(1e-6, z1 - z0)
                return self.y_at(k, x) * (1 - a) + self.y_at(k + 1, x) * a
        return self.y_at(self.top, x)

    def yaw(self, x, z, s=1):
        """the outward normal of the side at (x, z) in plan"""
        d = (self.side(x + 0.4, z) - self.side(x - 0.4, z)) / 0.8
        return Vector((-d, s, 0)).normalized()

    def build(self, P, side='hull', bottom='bottom', boot='boot', deck='deck'):
        n = self.n
        ts = [0.5 - 0.5 * math.cos(PI * i / n) for i in range(n + 1)]
        for s in (1, -1):
            for k in range(self.top):
                zt = self.lv[k + 1]['z']
                kk = bottom if zt <= 0 else (boot if self.lv[k]['z'] == 0 else side)
                vs = []
                for t in ts:
                    vs += [self.pt(k, t, s), self.pt(k + 1, t, s)]
                P._add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], kk)
                for i in (0, n):                       # the transom / stem closing faces
                    a, b = self.pt(k, ts[i], s), self.pt(k + 1, ts[i], s)
                    if a.y * s > 1e-3 or b.y * s > 1e-3:
                        P.face([a, b, Vector((b.x, 0, b.z)), Vector((a.x, 0, a.z))], kk)
        vs = []
        for t in ts:
            vs += [self.pt(0, t, 1), self.pt(0, t, -1), self.pt(self.top, t, 1), self.pt(self.top, t, -1)]
        P._add(vs, [(4 * i, 4 * i + 1, 4 * i + 5, 4 * i + 4) for i in range(n)], bottom)
        P._add(vs, [(4 * i + 2, 4 * i + 6, 4 * i + 7, 4 * i + 3) for i in range(n)], deck)

    def block(self, P, x0, x1, z0, z1, key, inset=0.0, key_top=None, step=3.0, wmax=None, zfun=None):
        """a deck-house / forecastle that follows the hull's plan: from x0 to x1, z0 to z1, set in by `inset`"""
        n = max(1, int(abs(x1 - x0) / step))
        vs = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = max(0.05, self.half(x) - inset)
            if wmax:
                y = min(y, wmax)
            zt = z1 if zfun is None else zfun(x)
            vs += [(x, y, z0), (x, y, zt), (x, -y, zt), (x, -y, z0)]
        sides, tops = [], []
        for i in range(n):
            a, b = 4 * i, 4 * i + 4
            sides += [(a, b, b + 1, a + 1), (a + 3, a + 2, b + 2, b + 3)]
            tops.append((a + 1, b + 1, b + 2, a + 2))
        sides += [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]
        P._add(vs, sides, key)
        P._add(vs, tops, key_top or key)

    def strake(self, P, x0, x1, z, h, key, out=0.05, step=3.0, zfun=None):
        """a stripe / raised strake on both sides of the hull (z = its lower edge, h high)"""
        n = max(1, int(abs(x1 - x0) / step))
        for s in (1, -1):
            vs = []
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                zz = z if zfun is None else zfun(x)
                vs += [(x, s * (self.side(x, zz) + out), zz), (x, s * (self.side(x, zz + h) + out), zz + h)]
            P._add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], key)

    def ports(self, P, xs, z, r=0.16, key='glass', zfun=None, brass=None):
        for x in xs:
            zz = z if zfun is None else zfun(x)
            for s in (1, -1):
                nrm = self.yaw(x, zz, s)
                c = Vector((x, s * self.side(x, zz), zz))
                if brass:
                    P.disc(c + nrm * 0.03, r * 1.5, nrm, brass, n=8)
                P.disc(c + nrm * 0.05, r, nrm, key, n=8)

    def edge(self, x0, x1, step=2.5, s=1, inset=0.15, z=0.0):
        n = max(1, int(abs(x1 - x0) / step))
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        return [Vector((x, s * max(0.02, self.half(x) - inset), self.deck_z(x) + z)) for x in xs]


def rail(P, pts, h=1.05, key='wire', every=2.5, rails=2, w=0.04, canvas=None):
    """stanchions and rails along a polyline of deck points (canvas = a key for a dodger filling it in)"""
    pts = [Vector(p) for p in pts]
    up = Vector((0, 0, h))
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(round((b - a).length / every)))
        for i in range(n):
            p = a + (b - a) * (i / n)
            P.rod(p, p + up, w, key, n=3)
        for r in range(rails):
            o = up * ((r + 1) / rails)
            P.rod(a + o, b + o, w * 0.8, key, n=3)
        if canvas:
            P.face([a + up * 0.08, b + up * 0.08, b + up * 0.97, a + up * 0.97], canvas)
    P.rod(pts[-1], pts[-1] + up, w, key, n=3)


def rig(P, a, b, key='wire', w=0.05):
    P.rod(a, b, w, key, n=3)


def funnel(P, x, z0, z1, r, key='funnel', n=14, oval=1.0, rake=0.0, band=0.12, top='soot', ribs=2, y=0.0, pipe=True, casing=0.0, key_casing=None):
    """a funnel from z0 to z1 (rake = metres the top sits aft); the top band is black, with ribs and a steam pipe.
    returns the top centre (for smoke)"""
    h = z1 - z0
    at = lambda f: Vector((x - rake * f, y, z0 + h * f))
    if casing:
        P.cyl(at(0), at(casing / h), r * 1.22, key_casing or key, n=n, oval=oval)
    P.cyl(at(0), at(1 - band), r, key, n=n, oval=oval, caps=False)
    if band:
        P.cyl(at(1 - band), at(1), r * 1.005, top, n=n, oval=oval, key_cap='dark')
    P.cyl(at(1 - 0.012), at(1.004), r * 1.07, top if band else key, n=n, oval=oval, key_cap='dark')
    for i in range(ribs):
        f = (i + 1) / (ribs + 1) * (1 - band)
        P.cyl(at(f - 0.006), at(f + 0.006), r * 1.035, key, n=n, oval=oval, caps=False)
    if pipe:
        P.cyl(at(0) + Vector((-r * oval - 0.18, 0, 0)), at(0.97) + Vector((-r * oval - 0.18, 0, 0)), 0.13, key, n=6)
    return tuple(at(1.0))


def mast(P, x, z0, z1, r, key='mast', tops=(), yards=(), rake=0.0, y=0.0, n=8, pole=0.55):
    """a pole mast: tops = [(z, radius, height)] round fighting tops / platforms, yards = [(z, half-length)].
    `pole` = where the thicker lower mast ends (fraction). returns a function z -> point on the mast"""
    h = z1 - z0
    at = lambda z: Vector((x - rake * (z - z0) / h, y, z))
    zm = z0 + h * pole
    P.cyl(at(z0), at(zm), r, key, n=n, r2=r * 0.72)
    P.cyl(at(zm - 0.6), at(z1), r * 0.42, key, n=6, r2=r * 0.2)
    P.cyl(at(z1), at(z1 + 0.25), r * 0.35, key, n=6)                     # the truck
    for z, tr, th in tops:
        P.cyl(at(z - th * 0.9), at(z), r * 0.9, key, n=10, r2=tr * 0.92)   # the flared underside
        P.cyl(at(z), at(z + th), tr, key, n=10, key_cap='dark')
        P.cyl(at(z + th), at(z + th + 0.06), tr * 1.04, key, n=10, key_cap='dark')
    for z, hl in yards:
        P.cyl(at(z) + Vector((0, -hl, 0)), at(z) + Vector((0, hl, 0)), r * 0.16, key, n=5)
    return at


def cowl(P, c, h, r, key='vent', key_in='ventin', yaw=0.0):
    """a ventilator cowl: a pipe with a bell mouth facing `yaw` (0 = forward)"""
    with P.at(c, (0, 0, yaw)):
        P.tube([(0, 0, 0), (0, 0, h * 0.7), (r * 0.35, 0, h * 0.93), (r * 1.25, 0, h)], [r * 0.6, r * 0.62, r * 0.85, r * 1.25], key, n=8)
        P.disc((r * 1.27, 0, h), r * 1.12, (1, 0, 0.05), key_in, n=8)


def boat(P, c, L=8.5, key='boat', key_in='wood_lt', yaw=0.0, b=None, d=None, cover=None, stripe='mahog'):
    """a ship's boat (c = the keel's middle)"""
    b = b or L * 0.27
    d = d or L * 0.12
    with P.at(c, (0, 0, yaw)):
        rings = []
        for u, w, zz in ((-0.5, 0.25, 0.22), (-0.36, 0.78, 0.06), (0.0, 1.0, 0.0), (0.33, 0.8, 0.05), (0.5, 0.04, 0.2)):
            x, y = u * L, w * b / 2
            rings.append([Vector((x, -y, d + zz * d)), Vector((x, -y * 0.72, 0.38 * d + zz * d)), Vector((x, 0, zz * d * 1.6)),
                          Vector((x, y * 0.72, 0.38 * d + zz * d)), Vector((x, y, d + zz * d))])
        vs = [p for r_ in rings for p in r_]
        P._add(vs, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(4) for j in range(4)], key)
        P.face(rings[0], key)
        for i in range(4):
            a, bb = rings[i], rings[i + 1]
            P.face([a[0], a[4], bb[4], bb[0]], cover or key_in)
            if stripe:
                for j in (0, 4):
                    o = Vector((0, (0.02 if j else -0.02), 0))
                    dn = Vector((0, 0, d * 0.16))
                    P.face([a[j] + o, bb[j] + o, bb[j] + o - dn, a[j] + o - dn], stripe)
        if not cover:
            for u in (-0.25, 0.0, 0.22):
                P.box((u * L, 0, d * 0.82), (L * 0.035, b * 0.86, 0.04), 'mahog')


def davits(P, x0, x1, y, z, h, out, key='vent', r=0.08, s=1):
    """a pair of radial davits at x0 and x1 on the side s, curving outboard by `out`; falls hang from their heads"""
    for x in (x0, x1):
        P.tube([(x, s * y, z), (x, s * y, z + h * 0.62), (x, s * (y + out * 0.35), z + h * 0.92), (x, s * (y + out), z + h)], r, key, n=6)
        rig(P, (x, s * (y + out), z + h), (x, s * (y + out), z + h * 0.45), 'rope', 0.03)


def anchor(P, c, s, key='iron_plain', size=1.0):
    """a stockless anchor hung flat against the bow on side s"""
    with P.at(c, None, (1, s, 1)):
        k = size
        P.box((0, 0.06, 0.5 * k), (0.16 * k, 0.12, 1.5 * k), key)
        P.box((0, 0.06, -0.2 * k), (0.9 * k, 0.16, 0.22 * k), key)
        for q in (-1, 1):
            P.box((q * 0.42 * k, 0.06, 0.1 * k), (0.16 * k, 0.14, 0.7 * k), key, rot=(0, q * 0.35, 0))
        P.cyl((0, 0.0, 1.3 * k), (0, 0.2, 1.3 * k), 0.16 * k, key, n=8)


def turret(name, mats, parent, loc, yaw=0.0, size=(9.0, 7.4, 2.5), cal=0.305, blen=9.0, sep=1.15, guns=2, round_=False,
           barbette=0.9, key='turret', key_gun='barrel', elev=0.03, hoods=True):
    """a gun turret as its own object (rotation_euler.z trains it): a sloped-face house (or a round drum), the
    barbette under it, twin barrels with a thicker jacket"""
    P = Part(name, mats, parent, loc, (0, 0, yaw))
    L, W, Hh = size
    if round_:
        P.cyl((0, 0, 0), (0, 0, Hh), W / 2, key, n=14)
        P.cyl((0, 0, Hh), (0, 0, Hh + 0.12), W / 2 * 0.96, key, n=14)
        front = W / 2 * 0.92
    else:
        bot = [(-0.5 * L, -0.26 * W), (-0.36 * L, -0.5 * W), (0.2 * L, -0.5 * W), (0.5 * L, -0.3 * W), (0.5 * L, 0.3 * W), (0.2 * L, 0.5 * W), (-0.36 * L, 0.5 * W), (-0.5 * L, 0.26 * W)]
        top = [(-0.47 * L, -0.24 * W), (-0.34 * L, -0.46 * W), (0.12 * L, -0.46 * W), (0.26 * L, -0.27 * W), (0.26 * L, 0.27 * W), (0.12 * L, 0.46 * W), (-0.34 * L, 0.46 * W), (-0.47 * L, 0.24 * W)]
        P.loft([[(x, y, 0) for x, y in bot], [(x, y, Hh * 0.42) for x, y in bot], [(x, y, Hh) for x, y in top]], key)
        front = 0.36 * L
    if barbette:
        P.cyl((0, 0, -barbette), (0, 0, 0.02), min(W, L) / 2 * 0.93, key, n=14)
    if hoods:
        for y in ((-0.3 * W, 0.0, 0.3 * W) if not round_ else (-0.25 * W, 0.25 * W)):
            P.box((-0.05 * L if not round_ else 0.0, y, Hh + 0.2), (0.7, 0.6, 0.45), key)
    zc = Hh * 0.46
    for y in ([0.0] if guns == 1 else [-sep, sep]):
        d = Vector((math.cos(elev), 0, math.sin(elev)))
        p0 = Vector((front - 0.6, y, zc))
        P.cyl(p0, p0 + d * (blen * 0.42 + 0.6), cal * 1.55, key_gun, n=10)
        P.cyl(p0 + d * (blen * 0.42 + 0.6), p0 + d * (blen + 0.6), cal * 1.2, key_gun, n=10, r2=cal * 0.92)
        P.cyl(p0 + d * (blen + 0.6), p0 + d * (blen + 0.62), cal * 0.5, 'dark', n=8)
        P.box((front - 0.05, y, zc), (0.5, cal * 5.0, cal * 5.5), 'dark')          # the port
    return P.finish()


def casemate(P, c, nrm, ang=0.0, blen=5.0, cal=0.18, key='shield', key_gun='barrel', w=2.0, h=1.5):
    """a broadside gun in a wall at c with outward normal nrm (in plan): a dark port, a rounded shield, the barrel
    trained `ang` from abeam (+ = forward)"""
    c, nrm = Vector(c), Vector(nrm).normalized()
    tang = Vector((1, 0, 0)) - nrm * nrm.x
    tang.normalize()
    P.box(c + nrm * 0.03, (w, 0.12, h), 'dark', rot=(0, 0, math.atan2(tang.y, tang.x)))
    P.cyl(c + Vector((0, 0, -h * 0.42)), c + Vector((0, 0, h * 0.42)), w * 0.3, key, n=8)
    d = (nrm * math.cos(ang) + tang * math.sin(ang)).normalized()
    P.cyl(c, c + d * blen * 0.4, cal * 1.5, key_gun, n=8)
    P.cyl(c + d * blen * 0.4, c + d * blen, cal * 1.15, key_gun, n=8, r2=cal * 0.9)


def deck_gun(P, c, yaw=0.0, cal=0.1, blen=3.6, key='shield', key_gun='barrel', shield=True):
    """a pedestal gun with a curved shield (4-inch / 3-inch deck guns)"""
    with P.at(c, (0, 0, yaw)):
        P.cyl((0, 0, 0), (0, 0, 0.9), 0.22, key_gun, n=8, r2=0.14)
        P.cyl((-0.7, 0, 1.05), (blen * 0.35, 0, 1.05), cal * 1.6, key_gun, n=8)
        P.cyl((blen * 0.35, 0, 1.05), (blen, 0, 1.05), cal * 1.2, key_gun, n=8, r2=cal * 0.9)
        if shield:
            p = lambda a, zz: (0.75 * math.cos(R(a)) - 0.2, 0.9 * math.sin(R(a)), zz)
            for a0, a1 in ((-60, -20), (-20, 20), (20, 60)):
                P.face([p(a0, 0.35), p(a1, 0.35), p(a1, 1.75), p(a0, 1.75)], key)


def searchlight(name, mats, parent, loc, yaw=0.0, tilt=0.0, r=0.38, light=0.0, beam=0.0, spot_deg=7.0):
    """a searchlight drum on its trunnion as its own object: rotation_euler = (0, -tilt, yaw). light = a real spot's
    watts (0 = none), beam = the length of a faint visible beam cone (0 = none)"""
    P = Part(name, mats, parent, loc, (0, -tilt, yaw))
    P.cyl((-r * 0.9, 0, 0), (r * 0.75, 0, 0), r, 'iron_plain', n=12)
    P.cyl((r * 0.75, 0, 0), (r * 0.8, 0, 0), r * 1.06, 'brass', n=12, key_cap='lamp')
    P.cyl((-r * 0.9, 0, 0), (-r * 1.15, 0, 0), r * 0.7, 'iron_plain', n=10, r2=r * 0.3)
    if beam:
        P.cyl((r * 0.85, 0, 0), (beam, 0, 0), r * 0.9, 'beamvol', n=12, r2=r + beam * math.tan(R(spot_deg) / 2), caps=False)
    ob = P.finish()
    if light:
        ld = bpy.data.lights.new(name + '_spot', 'SPOT')
        ld.energy, ld.spot_size, ld.spot_blend, ld.color = light, R(spot_deg), 0.25, (1.0, 0.95, 0.82)
        lo = _link(bpy.data.objects.new(name + '_spot', ld))
        lo.parent = ob
        lo.location, lo.rotation_euler = (r, 0, 0), (0, -PI / 2, 0)
    return ob


def _sl_stand(P, c, h=0.9, r=0.38):
    P.cyl(c, (c[0], c[1], c[2] + h - r * 1.1), 0.1, 'iron_plain', n=6)
    for s in (-1, 1):
        P.box((c[0], c[1] + s * (r + 0.05), c[2] + h - r * 0.5), (0.1, 0.05, r * 1.3), 'iron_plain')
    P.box((c[0], c[1], c[2] + h - r * 1.12), (0.12, 2 * r + 0.14, 0.06), 'iron_plain')


def windows(P, a0, a1, b, z, n, w, h, key='glass', axis='x'):
    """a row of n panes: along x from a0 to a1 on the wall y = b (axis 'x'), or along y on the wall x = b (axis 'y')"""
    for i in range(n):
        u = a0 + (a1 - a0) * (i + 0.5) / n
        if axis == 'x':
            P.box((u, b, z), (w, 0.06, h), key)
        else:
            P.box((b, u, z), (0.06, w, h), key)


def dress_ship(P, pts, every=1.6, size=0.9, seed=3):
    """signal flags along a line of points (dressing ship)"""
    rp = random.Random(seed)
    cols = ['fl_red', 'fl_white', 'fl_blue', 'gold', 'fl_red', 'fl_blue', 'fl_white']
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / every))
        d = (b - a).normalized()
        for i in range(n):
            p = a + (b - a) * ((i + 0.2) / n)
            q = p + d * size * 0.9
            dn = Vector((0, 0, -size * 0.75))
            k = rp.choice(cols)
            if rp.random() < 0.3:
                P.face([p, q, (p + q) / 2 + dn], k)
            else:
                P.face([p, q, q + dn, p + dn], k)
        rig(P, a, b, 'rope', 0.03)


WARSHIP_LV = [LV(-1.0, 0.45, xb=-7.0, xs=10.0, pb=1.6, ps=1.6), LV(-0.5, 0.94, xb=1.2, xs=5.0, pb=1.9, ps=1.9),
              LV(0.0, 1.0, xb=-1.0, xs=1.6, pb=2.0, ps=2.2, qs=1.5), LV(0.06, 1.0, xb=-1.2, xs=1.3, pb=2.0, ps=2.2, qs=1.6),
              LV(0.55, 0.985, xb=-1.9, xs=0.5, pb=2.2, ps=2.2, qs=2.0), LV(1.0, 0.95, xb=-2.5, xs=0.0, pb=2.5, ps=2.2, qs=2.0)]
NAVY_SCHEMES = {
    'white': dict(hull='hull_white', boot='antifoul', bottom='antifoul', upper='buff', citadel='white', funnel='buff', mast='buff',
                  turret='white', barrel='white', shield='white', vent='buff', ventin='red', boat='white'),
    'grey': dict(hull='hull_grey', boot='antifoul', bottom='antifoul', upper='grey', citadel='grey', funnel='grey', mast='grey',
                 turret='grey', barrel='gun', shield='grey', vent='grey', ventin='grey_dk', boat='grey'),
    'grey_buff': dict(hull='hull_grey', boot='antifoul', bottom='antifoul', upper='grey', citadel='grey', funnel='buff', mast='grey',
                      turret='grey', barrel='gun', shield='grey', vent='grey', ventin='red', boat='white'),
}


def _scheme(scheme, over):
    o = dict(NAVY_SCHEMES[scheme]) if scheme in NAVY_SCHEMES else {}
    o.update(over or {})
    return o


def _ship_done(root, vk, mats, smoke, tops, wind, r0, length, flags, flag_list):
    name = root.name
    vk['smoke'] = ''
    if smoke:
        rp = random.Random(zlib.crc32(name.encode()))
        w = Vector((wind[0], wind[1], 0)).normalized()
        puffs = []
        for p0 in tops:
            puffs += _puff_line(rp, p0, w, length, 0.30, r0 * float(smoke), r0 * 5.5 * float(smoke), 15, r0 * 1.6)
        vk['smoke'] = soft_puffs(name + '_smoke', root, puffs, 'smoke').name
    vk['flags'] = []
    if flags:
        for nm, top, width, kind, stars in flag_list:
            f = flag(name + '_flag_' + nm, mats, root, top, width, kind, fly=(wind[0], wind[1]), stars=stars)
            vk['flags'].append(f.name)
    _store(root, vk)
    return root


# ------------------------------------------------------------------ 1. Connecticut class, 1907 (the Great White Fleet)
def connecticut(name='connecticut', loc=(0, 0, 0), yaw=0.0, scheme='white', flags=True, jack=False, smoke=1.0, wear=0.35,
                funnels=3, train=(0.0, 0.0), wing_train=25.0, wind=(-1.0, 0.12), detail=1, over=None, dressed=False):
    """Connecticut-class battleship as in Dec 1907: 139.1 m, 23.4 m beam, white hull, buff upperworks, three funnels,
    two pole (military) masts, twin 12-inch turrets fore and aft, four twin 8-inch wing turrets, twelve 7-inch casemate
    guns, ram bow with the gilded scroll. detail 0 drops rails, portholes and small fittings (far ships of the column).
    train = (fore, aft) turret training in degrees; funnels 2 or 3 gives the fleet some variety."""
    mats = Mats(name, wear, _scheme(scheme, over))
    root = _root(name, loc, yaw, 'connecticut', mats)
    H = Hull(139.1, 23.4, 6.5, 7.5, WARSHIP_LV, eb=0.36, es=0.27, n=34)
    D = H.D
    Ph = Part(name + '_hull', mats, root)
    H.build(Ph)
    H.strake(Ph, -46, 44, 1.5, 0.12, 'boot_black', out=0.07)                    # the top of the belt
    P = Part(name + '_body', mats, root)
    # ---- the citadel between the wing turrets, the narrower houses fore and aft of it
    Z1 = D + 2.6
    H.block(P, -17.5, 13.0, D, Z1, 'citadel', inset=1.9, key_top='deck')
    H.block(P, 13.0, 27.5, D, Z1, 'citadel', inset=1.0, wmax=4.6, key_top='deck')
    H.block(P, -31.5, -17.5, D, Z1, 'citadel', inset=1.0, wmax=4.6, key_top='deck')
    for s in (1, -1):
        for x in (-13.5, -8.5, -3.5, 1.5, 6.5, 10.5):                              # the 3-inch ports in the citadel
            y = H.half(x) - 1.9
            P.box((x, s * y, D + 1.25), (1.1, 0.1, 0.55), 'dark')
            P.cyl((x, s * y, D + 1.25), (x, s * (y + 1.3), D + 1.25), 0.06, 'barrel', n=6)
    # ---- funnels
    fx = [10.5, -0.5, -11.5] if funnels == 3 else [7.0, -8.0]
    tops = [funnel(P, x, Z1, 25.5, 1.78, 'funnel', casing=1.6, key_casing='upper', ribs=3) for x in fx]
    for x in fx:
        for s in (1, -1):
            cowl(P, (x + 3.3, s * 3.3, Z1), 4.6, 0.62, yaw=0.25 * s)
            if detail:
                cowl(P, (x - 3.4, s * 4.6, Z1), 2.6, 0.4, yaw=0.5 * s)
    # ---- the conning tower, pilot house and flying bridge round the foremast
    P.cyl((25.2, 0, Z1), (25.2, 0, Z1 + 2.5), 1.75, 'citadel', n=12)
    P.box((26.6, 0, Z1 + 1.9), (0.8, 2.6, 0.2), 'dark')
    ZB = Z1 + 2.6
    P.box((23.2, 0, ZB + 0.08), (7.4, 16.5, 0.16), 'deck')                        # the bridge deck with wings
    P.box((24.4, 0, ZB + 1.3), (3.4, 4.4, 2.3), 'upper')
    windows(P, -1.9, 1.9, 26.12, ZB + 1.65, 5, 0.55, 0.6, axis='y')
    for s in (1, -1):
        windows(P, 23.0, 25.8, s * 2.22, ZB + 1.65, 3, 0.6, 0.6)
        for x in (20.4, 26.0):
            P.rod((x, s * 7.6, Z1), (x, s * 7.6, ZB), 0.14, 'upper')
    P.box((23.6, 0, ZB + 2.55), (5.6, 7.4, 0.12), 'upper')                        # the flying bridge
    if detail:
        rail(P, [(26.9, -8.2, ZB + 0.16), (26.9, 8.2, ZB + 0.16), (19.5, 8.2, ZB + 0.16)], 1.0, canvas='canvas_wt')
        rail(P, [(26.9, -8.2, ZB + 0.16), (19.5, -8.2, ZB + 0.16)], 1.0, canvas='canvas_wt')
        rail(P, [(26.4, -3.7, ZB + 2.6), (26.4, 3.7, ZB + 2.6)], 0.9, canvas='canvas_wt')
        for s in (1, -1):
            _sl_stand(P, (22.0, s * 7.0, ZB + 0.16))
            searchlight(name + '_sl%d' % (s + 1), mats, root, (22.0, s * 7.0, ZB + 0.87), yaw=s * 0.6)
    # ---- the aft bridge
    P.box((-27.5, 0, ZB + 0.08), (6.0, 13.0, 0.16), 'deck')
    P.box((-28.4, 0, ZB + 1.15), (2.6, 3.4, 2.0), 'upper')
    for s in (1, -1):
        for x in (-25.0, -30.0):
            P.rod((x, s * 6.0, Z1), (x, s * 6.0, ZB), 0.14, 'upper')
    if detail:
        rail(P, [(-24.6, -6.4, ZB + 0.16), (-30.4, -6.4, ZB + 0.16), (-30.4, 6.4, ZB + 0.16), (-24.6, 6.4, ZB + 0.16)], 1.0, canvas='canvas_wt')
    # ---- masts (pole masts with two tops: the 1907 rig, before the cage masts of 1909-11)
    fm = mast(P, 21.3, Z1, 44.0, 0.52, 'mast', tops=[(21.5, 1.9, 1.1), (28.5, 1.25, 0.8)], yards=[(34.5, 5.0), (39.0, 2.4)])
    mm = mast(P, -26.5, Z1, 44.0, 0.52, 'mast', tops=[(21.0, 1.9, 1.1), (28.0, 1.25, 0.8)], yards=[(34.5, 4.2)])
    P.rod(mm(31.0), mm(31.0) + Vector((-6.5, 0, 3.6)), 0.16, 'mast')              # the gaff
    P.cyl(mm(Z1 + 2.2), mm(Z1 + 2.2) + Vector((13.5, 0, 6.5)), 0.2, 'mast', n=6, r2=0.12)   # the boat boom
    rig(P, mm(26.5), mm(Z1 + 2.2) + Vector((13.5, 0, 6.5)))
    for mt, zt in ((fm, 22.6), (mm, 22.1)):
        for s in (1, -1):
            P.cyl(mt(zt) + Vector((0.2, s * 1.2, 0.35)), mt(zt) + Vector((0.75, s * 1.2, 0.35)), 0.3, 'iron_plain', n=8, key_cap='lamp')
    stem = Vector((H.ends(H.top)[1] - 0.3, 0, D))
    stern = Vector((H.ends(H.top)[0] + 0.5, 0, D))
    rig(P, fm(43.5), stem + Vector((0, 0, 0.3)))
    rig(P, fm(28.0), stem + Vector((-9, 0, 0.3)))
    rig(P, mm(43.5), stern + Vector((1.0, 0, 0.3)))
    for s in (1, -1):                                                              # the wireless aerial between the trucks
        rig(P, fm(42.0) + Vector((0, s * 1.2, 0)), mm(42.0) + Vector((0, s * 1.2, 0)), w=0.035)
        for mt, xx in ((fm, 21.3), (mm, -26.5)):
            for dx in (-3.0, -1.0, 1.6):
                rig(P, mt(21.4), (xx + dx, s * 4.4, Z1))
            rig(P, mt(33.5), (xx - 2.0, s * 4.4, Z1), w=0.035)
    # ---- boats on the skid beams, davits, the two boat cranes
    for s in (1, -1):
        for i, x in enumerate((5.0, -6.0, -15.0)):
            boat(P, (x, s * 6.4, Z1 + 1.15), 9.2 if i < 2 else 8.2)
            for dx in (-2.6, 2.6):
                P.box((x + dx, s * 6.4, Z1 + 0.6), (0.3, 3.0, 1.1), 'upper')
            if detail:
                davits(P, x - 3.4, x + 3.4, 7.3, Z1, 3.4, 1.0, 'vent', s=s)
        px, py = -6.0, H.half(-6.0) - 1.0                                          # the crane
        P.cyl((px, s * py, D), (px, s * py, D + 9.0), 0.42, 'upper', n=8, r2=0.3)
        P.cyl((px, s * py, D + 8.4), (px + 5.6, s * (py - 2.6), D + 12.2), 0.26, 'upper', n=6, r2=0.16)
        rig(P, (px, s * py, D + 9.0), (px + 5.6, s * (py - 2.6), D + 12.2))
        rig(P, (px + 5.6, s * (py - 2.6), D + 12.2), (px + 5.6, s * (py - 2.6), D + 8.0), 'rope', 0.04)
    # ---- the secondary battery: six 7-inch casemates a side on the gun deck
    hs = lambda x, z, s: Vector((x, s * H.side(x, z), z))
    for s in (1, -1):
        for x, a in ((28.0, 0.75), (17.5, 0.55), (6.5, 0.2), (-5.0, -0.2), (-15.5, -0.55), (-27.5, -0.75)):
            casemate(Ph, hs(x, 3.35, s), H.yaw(x, 3.35, s), ang=a, blen=5.4, cal=0.178)
        for x in (47.0, 52.0, -47.5, -53.0):                                       # 3-inch guns in the ends
            Ph.box(hs(x, 3.5, s), (0.9, 0.3, 0.6), 'dark')
            Ph.cyl(hs(x, 3.5, s), hs(x, 3.5, s) + Vector((0, s * 1.2, 0)), 0.06, 'barrel', n=6)
    if detail:
        H.ports(Ph, [x for x in [i * 3.1 - 63 for i in range(41)] if all(abs(x - c) > 1.8 for c in (28, 17.5, 6.5, -5, -15.5, -27.5))], 5.15, 0.17)
        H.ports(Ph, [34 + 3.0 * i for i in range(10)] + [-36 - 3.0 * i for i in range(10)], 2.7, 0.17)
    # ---- the bow: gilded scroll and shield, anchors, hawse pipes; the stern: staff
    for s in (1, -1):
        for i in range(7):
            x = 66.0 - 1.5 * i
            z = 5.0 + 0.45 * math.sin(i * 1.5)
            nrm = H.yaw(x, z, s)
            Ph.disc(hs(x, z, s) + nrm * 0.06, 0.62 - 0.05 * i, nrm, 'gold', n=8)
            Ph.disc(hs(x, z, s) + nrm * 0.09, 0.3 - 0.025 * i, nrm, 'hull', n=6)
        nrm = H.yaw(63.6, 4.4, s)
        Ph.disc(hs(63.6, 4.4, s) + nrm * 0.05, 0.42, nrm, 'dark', n=8, oval=0.7)
        anchor(Ph, (59.5, s * (H.side(59.5, 4.0) + 0.05), 3.2), s, size=1.5)
    Ph.box((H.ends(H.top)[1] - 0.2, 0, D - 0.9), (0.5, 0.9, 1.5), 'gold')
    P.rod(stem, stem + Vector((0.4, 0, 4.2)), 0.12, 'mast')
    P.rod(stern, stern + Vector((-1.6, 0, 6.2)), 0.14, 'mast')
    if detail:
        for s in (1, -1):
            rail(P, H.edge(-66, 65, 3.0, s), 1.05)
        for x in (58.0, 54.0, -60.0):                                              # capstans
            P.cyl((x, 0, D), (x, 0, D + 0.9), 0.55, 'iron_plain', n=8, r2=0.4)
        for x in (48.0, -52.0):
            P.box((x, 0, D + 0.3), (2.6, 2.2, 0.6), 'mahog')                       # skylights
    if dressed:
        dress_ship(P, [stem + Vector((0, 0, 4.0)), fm(44.0), mm(44.0), stern + Vector((-1.4, 0, 6.0))])
    Ph.finish()
    P.finish()
    # ---- turrets (their own objects)
    tur = [turret(name + '_t12f', mats, root, (36.0, 0, D + 0.9), R(train[0]), (9.4, 7.6, 2.5), 0.305, 9.4, 1.2).name,
           turret(name + '_t12a', mats, root, (-43.0, 0, D + 0.9), PI + R(train[1]), (9.4, 7.6, 2.5), 0.305, 9.4, 1.2).name]
    for i, (x, a) in enumerate(((17.6, 0.0), (-22.2, PI))):
        for s in (1, -1):
            yy = H.half(x) - 3.3
            tur.append(turret(name + '_t8%d%s' % (i, 'p' if s > 0 else 's'), mats, root, (x, s * yy, D + 0.7), a + s * R(wing_train) * (1 if a == 0 else -1),
                              (5.6, 4.7, 2.0), 0.203, 6.4, 0.75, barbette=0.7).name)
    vk = dict(length=139.1, beam=23.4, deck_z=D, funnel_tops=[list(t) for t in tops], turrets=tur, hull=Ph.ob.name, body=P.ob.name,
              mast_tops=[list(fm(44.0)), list(mm(44.0))], bridge=[24.4, 0.0, ZB + 0.16])
    fl = [('ensign', tuple(stern + Vector((-1.55, 0, 6.1))), 5.6, 'us', 46)]
    if jack:
        fl.append(('jack', tuple(stem + Vector((0.38, 0, 4.1))), 2.6, 'jack', 46))
    return _ship_done(root, vk, mats, smoke, tops, wind, 1.9, 70.0, flags, fl)


# ------------------------------------------------------------------ 2. USS Oregon (BB-3), 1898
def oregon(name='oregon', loc=(0, 0, 0), yaw=0.0, scheme='grey', flags=True, smoke=1.0, wear=0.6, train=(0.0, 0.0),
           wind=(-1.0, 0.12), mainmast=False, detail=1, over=None, dodger=True):
    """USS Oregon, Indiana class, as on the 1898 run round South America: 107 m, 21.1 m beam, very low freeboard, two
    round 13-inch turrets, four round 8-inch turrets high on the superstructure corners, two funnels, one military mast
    with fighting tops, two goose-neck boat cranes. scheme 'grey' (war paint, the plate), 'grey_buff' or 'white'."""
    mats = Mats(name, wear, _scheme(scheme, over))
    root = _root(name, loc, yaw, 'oregon', mats)
    lv = [dict(l) for l in WARSHIP_LV]
    for k, xb in enumerate((-6.0, 1.8, -0.4, -0.6, -1.4, -2.2)):
        lv[k]['xb'] = xb
    H = Hull(107.0, 21.1, 3.7, 7.3, lv, eb=0.36, es=0.3, n=30)
    D = H.D
    Ph = Part(name + '_hull', mats, root)
    H.build(Ph)
    P = Part(name + '_body', mats, root)
    Z1, Z2 = D + 2.5, D + 5.0
    H.block(P, -19.0, 19.0, D, Z1, 'citadel', inset=1.6, key_top='deck')          # the casemate deck house
    H.block(P, -13.0, 13.0, Z1, Z2, 'citadel', inset=1.6, wmax=5.2, key_top='deck')   # the house between the 8-inch turrets
    P.box((0, 0, Z2 + 0.08), (27.0, 13.5, 0.16), 'deck')                           # the boat / bridge deck over it
    for s in (1, -1):
        for x in (-11.0, -4.0, 4.0, 11.0):
            P.rod((x, s * 6.4, Z1), (x, s * 6.4, Z2), 0.16, 'upper')
        for x in (-7.5, 7.5):                                                      # the 6-inch casemates
            casemate(P, (x, s * (H.half(x) - 1.6), D + 1.25), (0, s, 0), ang=0.3 if x > 0 else -0.3, blen=4.2, cal=0.152, w=1.8, h=1.3)
        for x in (-15.5, -2.0, 2.0, 15.5):
            P.box((x, s * (H.half(x) - 1.6), D + 1.3), (0.9, 0.1, 0.5), 'dark')
            P.cyl((x, s * (H.half(x) - 1.6), D + 1.3), (x, s * (H.half(x) - 0.5), D + 1.3), 0.05, 'barrel', n=6)
    tops = [funnel(P, x, Z2, 22.4, 1.9, 'funnel', casing=1.6, key_casing='upper', ribs=2, band=0.14) for x in (5.4, -4.6)]
    for x in (5.4, -4.6):
        for s in (1, -1):
            cowl(P, (x + 3.0, s * 3.1, Z2), 5.2, 0.8, yaw=0.3 * s)
    # the conning tower, pilot house and bridge wings
    P.cyl((16.5, 0, Z1), (16.5, 0, Z2 + 0.2), 1.5, 'citadel', n=10)
    P.box((15.0, 0, Z2 + 1.25), (3.0, 3.6, 2.2), 'upper')
    windows(P, -1.5, 1.5, 16.52, Z2 + 1.6, 4, 0.55, 0.55, axis='y')
    P.box((15.2, 0, Z2 + 2.45), (4.6, 12.0, 0.12), 'deck')
    if detail:
        cv = 'canvas_wt' if dodger else None                # dodger=False: open rails (a camera on the bridge sees the bow)
        rail(P, [(17.4, -6.0, Z2 + 2.5), (17.4, 6.0, Z2 + 2.5), (13.0, 6.0, Z2 + 2.5)], 1.0, canvas=cv)
        rail(P, [(17.4, -6.0, Z2 + 2.5), (13.0, -6.0, Z2 + 2.5)], 1.0, canvas=cv)
        for s in (1, -1):
            rail(P, [(-13.4, s * 6.7, Z2 + 0.16), (13.4, s * 6.7, Z2 + 0.16)], 1.0)
    # the military mast (one, forward) with fighting tops and a searchlight platform
    fm = mast(P, 12.2, Z2, 36.0, 0.72, 'mast', tops=[(13.0, 1.5, 0.5), (20.4, 2.5, 1.35), (26.2, 2.1, 1.25)], yards=[(30.5, 4.8)], pole=0.7)
    stem = Vector((H.ends(H.top)[1] - 0.3, 0, D))
    stern = Vector((H.ends(H.top)[0] + 0.5, 0, D))
    rig(P, fm(35.5), stem + Vector((0, 0, 0.3)))
    rig(P, fm(26.5), stem + Vector((-7, 0, 0.3)))
    for s in (1, -1):
        for dx in (-2.4, 1.2):
            rig(P, fm(20.5), (12.2 + dx, s * 6.3, Z2))
        rig(P, fm(29.0), (9.0, s * 6.3, Z2), w=0.035)
    mtops = [list(fm(36.0))]
    if mainmast:
        mm = mast(P, -15.0, Z2, 27.0, 0.3, 'mast', yards=[(22.0, 2.5)])
        rig(P, fm(35.0), mm(26.5))
        rig(P, mm(26.5), stern + Vector((1, 0, 0.3)))
        mtops.append(list(mm(27.0)))
    else:
        rig(P, fm(35.5), stern + Vector((1, 0, 0.3)), w=0.04)
    P.cyl(fm(13.9) + Vector((0.5, 0, 0)), fm(13.9) + Vector((1.1, 0, 0)), 0.34, 'iron_plain', n=8, key_cap='lamp')
    # the aft house, boats, the two goose-neck cranes
    P.box((-12.0, 0, Z2 + 1.0), (2.4, 3.0, 1.8), 'upper')
    for s in (1, -1):
        boat(P, (-1.0, s * 4.6, Z2 + 1.1), 8.4)
        boat(P, (-9.5, s * 4.4, Z2 + 1.1), 7.4)
        for x in (-1.0, -9.5):
            for dx in (-2.2, 2.2):
                P.box((x + dx, s * 4.5, Z2 + 0.55), (0.25, 2.6, 1.0), 'upper')
        px, py = 0.5, H.half(0.5) - 2.2
        P.tube([(px, s * py, Z1), (px, s * py, Z1 + 7.5), (px, s * (py - 0.9), Z1 + 9.3), (px, s * (py - 3.6), Z1 + 10.0)], [0.36, 0.3, 0.26, 0.16], 'upper', n=6)
        rig(P, (px, s * (py - 3.6), Z1 + 10.0), (px, s * (py - 3.6), Z1 + 6.0), 'rope', 0.04)
    hs = lambda x, z, s: Vector((x, s * H.side(x, z), z))
    if detail:
        H.ports(Ph, [i * 2.9 - 49 for i in range(34) if abs(i * 2.9 - 49) > 20], 2.15, 0.16)
        H.ports(Ph, [i * 2.9 + 30 for i in range(7)] + [-30 - i * 2.9 for i in range(7)], 0.95, 0.15)
        for s in (1, -1):
            rail(P, H.edge(-50, 50, 3.0, s), 1.0)
    for s in (1, -1):
        nrm = H.yaw(49.5, 2.6, s)
        Ph.disc(hs(49.5, 2.6, s) + nrm * 0.05, 0.4, nrm, 'dark', n=8, oval=0.7)
        anchor(Ph, (45.5, s * (H.side(45.5, 2.4) + 0.05), 1.6), s, size=1.25)
    Ph.box((H.ends(H.top)[1] - 0.15, 0, D - 0.8), (0.4, 1.0, 1.2), 'gold')        # the bow crest
    P.rod(stem, stem + Vector((0.3, 0, 3.4)), 0.1, 'mast')
    P.rod(stern, stern + Vector((-1.2, 0, 5.2)), 0.12, 'mast')
    Ph.finish()
    P.finish()
    tur = [turret(name + '_t13f', mats, root, (30.0, 0, D + 1.0), R(train[0]), (9.6, 9.6, 2.7), 0.33, 8.8, 1.3, round_=True, barbette=1.0).name,
           turret(name + '_t13a', mats, root, (-30.0, 0, D + 1.0), PI + R(train[1]), (9.6, 9.6, 2.7), 0.33, 8.8, 1.3, round_=True, barbette=1.0).name]
    for i, (x, a) in enumerate(((16.0, 0.0), (-16.0, PI))):
        for s in (1, -1):
            tur.append(turret(name + '_t8%d%s' % (i, 'p' if s > 0 else 's'), mats, root, (x, s * 7.3, Z1 + 2.2), a + s * R(20) * (1 if a == 0 else -1),
                              (4.6, 4.6, 1.9), 0.203, 5.0, 0.7, round_=True, barbette=2.3).name)
    vk = dict(length=107.0, beam=21.1, deck_z=D, funnel_tops=[list(t) for t in tops], turrets=tur, hull=Ph.ob.name, body=P.ob.name,
              mast_tops=mtops, bridge=[15.2, 0.0, Z2 + 2.5], bow=[H.ends(H.top)[1], 0.0, D],
              top_lower=[12.2, 0.0, 20.4, 2.5, 1.35], top_upper=[12.2, 0.0, 26.2, 2.1, 1.25], Z1=Z1, Z2=Z2)
    fl = [('ensign', tuple(stern + Vector((-1.15, 0, 5.1))), 4.6, 'us', 45)]
    return _ship_done(root, vk, mats, smoke, tops, wind, 1.9, 60.0, flags, fl)


# ------------------------------------------------------------------ 3. USS Nashville (PG-7), 1898 / Colon 1903
def nashville(name='nashville', loc=(0, 0, 0), yaw=0.0, scheme='white', flags=True, smoke=0.6, wear=0.45, wind=(-1.0, 0.12),
              light=0.0, beam=0.0, sl_yaw=90.0, sl_tilt=-4.0, detail=1, over=None):
    """Gunboat USS Nashville: 71.2 m, 11.6 m beam, 3.4 m draught, two very tall thin funnels, two raked pole masts,
    eight 4-inch guns (four in hull sponsons, four on deck behind shields), a searchlight on the bridge roof
    (vk['searchlight'] = its object: rotation_euler = (0, -tilt, yaw); light = spot watts, beam = visible cone length).
    scheme 'white' (white and buff: peacetime, Colon 1903) or 'grey' (1898 war paint)."""
    mats = Mats(name, wear, _scheme(scheme, over))
    root = _root(name, loc, yaw, 'nashville', mats)
    lv = [LV(-1.0, 0.4, xb=-5.0, xs=6.0, pb=1.6, ps=1.6), LV(-0.5, 0.9, xb=0.6, xs=3.0, pb=1.9, ps=1.9),
          LV(0.0, 1.0, xb=-0.4, xs=1.2, pb=2.0, ps=2.2, qs=1.5), LV(0.08, 1.0, xb=-0.5, xs=1.0, pb=2.0, ps=2.2, qs=1.6),
          LV(0.6, 1.0, xb=-0.6, xs=0.3, pb=2.2, ps=2.2, qs=2.0), LV(1.0, 0.98, xb=-0.4, xs=-0.6, pb=2.4, ps=2.2, qs=2.0)]
    H = Hull(71.2, 11.6, 3.5, 3.4, lv, eb=0.4, es=0.3, sheer=(1.3, 0.5), n=28)
    D = H.D
    Ph = Part(name + '_hull', mats, root)
    H.build(Ph)
    P = Part(name + '_body', mats, root)
    dz = H.deck_z
    Z1 = D + 2.2
    H.block(P, -15.0, 16.0, D, Z1, 'citadel', inset=1.5, key_top='deck')           # the long deck house
    for s in (1, -1):
        windows(P, -14.0, 15.0, s * (H.half(0) - 1.47), D + 1.3, 12, 0.5, 0.5)
    # the bridge: chart house, pilot house, wings, the searchlight on the roof
    P.box((17.5, 0, Z1 + 1.1), (3.4, 3.6, 2.2), 'upper')
    windows(P, -1.5, 1.5, 19.22, Z1 + 1.45, 4, 0.55, 0.6, axis='y')
    for s in (1, -1):
        windows(P, 16.2, 18.8, s * 1.82, Z1 + 1.45, 3, 0.55, 0.6)
    P.box((17.3, 0, Z1 + 0.06), (4.6, 10.6, 0.12), 'deck')
    P.box((17.5, 0, Z1 + 2.26), (4.0, 4.6, 0.12), 'upper')
    if detail:
        rail(P, [(19.6, -5.3, Z1 + 0.12), (19.6, 5.3, Z1 + 0.12), (15.0, 5.3, Z1 + 0.12)], 1.0, canvas='canvas_wt')
        rail(P, [(19.6, -5.3, Z1 + 0.12), (15.0, -5.3, Z1 + 0.12)], 1.0, canvas='canvas_wt')
        rail(P, [(19.4, -2.2, Z1 + 2.32), (19.4, 2.2, Z1 + 2.32)], 0.9)
    _sl_stand(P, (17.5, 0, Z1 + 2.32), h=1.1, r=0.42)
    sl = searchlight(name + '_searchlight', mats, root, (17.5, 0, Z1 + 2.32 + 1.1 - 0.21), R(sl_yaw), R(sl_tilt), 0.42, light, beam)
    # funnels: tall and thin, slightly raked; cowls
    tops = [funnel(P, x, Z1, 18.5, 0.86, 'funnel', rake=0.9, band=0.0 if scheme == 'white' else 0.1, ribs=2, casing=1.0, key_casing='upper') for x in (4.0, -5.0)]
    for x in (8.5, -0.5, -9.5):
        for s in (1, -1):
            cowl(P, (x, s * 2.4, Z1), 2.6, 0.4, yaw=0.3 * s)
    fm = mast(P, 13.5, Z1, 26.0, 0.26, 'mast', rake=1.6, yards=[(19.0, 3.4)], tops=[(12.5, 0.8, 0.4)], pole=0.6)
    mm = mast(P, -19.5, dz(-19.5), 25.0, 0.26, 'mast', rake=1.8, yards=[(18.0, 2.6)], pole=0.6)
    P.rod(mm(15.0), mm(15.0) + Vector((-4.5, 0, 2.6)), 0.1, 'mast')
    stem = Vector((H.ends(H.top)[1] - 0.2, 0, dz(40)))
    stern = Vector((H.ends(H.top)[0] + 0.4, 0, dz(-40)))
    rig(P, fm(25.5), stem)
    rig(P, fm(25.5), mm(24.5), w=0.035)
    rig(P, mm(24.5), stern)
    for s in (1, -1):
        for mt, xx, zz in ((fm, 13.5, Z1), (mm, -19.5, dz(-19.5))):
            for dx in (-2.2, -0.8):
                rig(P, mt(18.5), (xx + dx, s * (H.half(xx) - 0.4 if zz != Z1 else 3.9), zz), w=0.04)
        # boats in davits abreast the funnels
        boat(P, (-1.0, s * (H.half(-1) - 0.2), Z1 + 0.9), 7.6)
        boat(P, (-10.5, s * (H.half(-10.5) - 0.3), Z1 + 0.9), 6.6)
        if detail:
            davits(P, -4.0, 2.0, H.half(-1) - 1.3, D, 4.3, 1.2, 'vent', s=s)
            davits(P, -13.0, -8.0, H.half(-10.5) - 1.3, D, 4.3, 1.1, 'vent', s=s)
    # guns: 4-inch on the forecastle and poop behind shields, four in sponsons in the hull side
    for x, a in ((27.5, 0.0), (-28.5, PI)):
        deck_gun(P, (x, 0, dz(x)), a, 0.102, 3.9)
    hs = lambda x, z, s: Vector((x, s * H.side(x, z), z))
    for s in (1, -1):
        for x, a in ((20.5, 0.5), (-22.0, -0.5)):
            casemate(Ph, hs(x, 2.2, s), H.yaw(x, 2.2, s), ang=a, blen=3.4, cal=0.102, w=1.5, h=1.15)
        for x in (8.0, -8.5):
            deck_gun(P, (x, s * (H.half(x) - 0.75), D), s * PI / 2, 0.06, 2.0)
        nrm = H.yaw(31.5, 2.5, s)
        Ph.disc(hs(31.5, 2.5, s) + nrm * 0.05, 0.3, nrm, 'dark', n=8, oval=0.7)
        anchor(Ph, (29.0, s * (H.side(29.0, 2.2) + 0.05), 1.5), s, size=1.0)
        if detail:
            rail(P, H.edge(-34, 34, 2.5, s), 1.0)
    if detail:
        H.ports(Ph, [i * 2.4 - 30 for i in range(26) if abs(i * 2.4 - 30 - 20.5) > 1.5 and abs(i * 2.4 - 30 + 22) > 1.5], 2.1, 0.14, zfun=lambda x: dz(x) - 1.35)
    P.rod(stem, stem + Vector((0.3, 0, 2.6)), 0.08, 'mast')
    P.rod(stern, stern + Vector((-1.0, 0, 4.4)), 0.1, 'mast')
    Ph.finish()
    P.finish()
    vk = dict(length=71.2, beam=11.6, deck_z=D, funnel_tops=[list(t) for t in tops], hull=Ph.ob.name, body=P.ob.name, searchlight=sl.name,
              mast_tops=[list(fm(26.0)), list(mm(25.0))], bridge=[17.3, 0.0, Z1 + 0.12])
    fl = [('ensign', tuple(stern + Vector((-0.95, 0, 4.3))), 3.6, 'us', 45)]
    return _ship_done(root, vk, mats, smoke, tops, wind, 1.0, 34.0, flags, fl)


# ------------------------------------------------------------------ 4. SS Ancon, 1902 (first transit, Aug 15 1914)
MERCHANT_LV = [LV(-1.0, 0.72, xb=-3.0, xs=7.0, pb=2.2, ps=1.7), LV(-0.45, 0.97, xb=-0.3, xs=3.2, pb=2.6, ps=2.0),
               LV(0.0, 1.0, xb=-0.2, xs=3.6, pb=2.8, ps=2.2, qs=1.3), LV(0.06, 1.0, xb=-0.2, xs=3.2, pb=2.8, ps=2.2, qs=1.4),
               LV(0.62, 1.0, xb=-0.1, xs=0.9, pb=3.0, ps=2.4, qs=2.0), LV(1.0, 1.0, xb=0.0, xs=-2.2, pb=3.2, ps=2.6, qs=2.0)]


def ancon(name='ancon', loc=(0, 0, 0), yaw=0.0, flags=True, dressed=True, smoke=0.7, wear=0.5, wind=(-1.0, 0.12), detail=1, over=None):
    """SS Ancon (Panama Railroad Steamship Co., built 1902 as Shawmut): 149 m, 17.7 m beam, black hull, white
    superstructure, one tall funnel, two masts with derricks, a plumb stem and a counter stern, riding light as on
    Aug 15 1914. dressed = signal flags over the mastheads (she was dressed for the opening)."""
    o = dict(hull='hull_black', boot='antifoul', bottom='antifoul', upper='white', funnel='soot', mast='iron2', vent='soot', ventin='red', boat='white', deckc='deck')
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'ancon', mats)
    H = Hull(149.0, 17.7, 7.4, 6.6, MERCHANT_LV, eb=0.3, es=0.26, sheer=(1.5, 0.9), n=34)
    D = H.D
    dz = H.deck_z
    Ph = Part(name + '_hull', mats, root)
    H.build(Ph)
    H.strake(Ph, -71, 73.5, 0.42, 0.22, 'fl_white', out=0.04)                      # the white line over the boot topping
    P = Part(name + '_body', mats, root)
    fo = lambda x: dz(x) + 2.4
    # forecastle, bridge deck (midship island), poop: the three islands are hull-coloured, houses white
    H.block(Ph, 53.0, 74.4, D, D, 'hull', key_top='deckc', zfun=fo)
    H.block(Ph, -27.0, 26.0, D, D + 2.5, 'hull', key_top='deckc')
    H.block(Ph, -74.0, -52.0, D, D, 'hull', key_top='deckc', zfun=lambda x: dz(x) + 2.3)
    ZA = D + 2.5
    H.block(P, -25.0, 24.0, ZA, ZA + 2.5, 'upper', inset=1.5, key_top='deckc')    # promenade deck house
    H.block(P, -22.0, 9.0, ZA + 2.5, ZA + 4.9, 'upper', inset=2.6, key_top='deckc')   # boat deck house
    P.box((16.5, 0, ZA + 3.75), (9.0, 11.0, 2.5), 'upper')                         # the bridge front block
    P.box((17.5, 0, ZA + 6.2), (5.6, 8.0, 2.4), 'upper')                           # the pilot house
    P.box((17.3, 0, ZA + 5.06), (8.0, 17.4, 0.12), 'deckc')                        # bridge wings
    P.box((17.5, 0, ZA + 7.46), (6.4, 9.0, 0.12), 'upper')
    windows(P, -3.6, 3.6, 20.32, ZA + 6.5, 7, 0.7, 0.75, axis='y')
    windows(P, -4.8, 4.8, 21.02, ZA + 3.9, 6, 0.42, 0.42, axis='y')
    for s in (1, -1):
        windows(P, 15.2, 20.0, s * 4.02, ZA + 6.5, 4, 0.7, 0.75)
        windows(P, -23.5, 22.5, s * (H.half(0) - 1.47), ZA + 1.35, 20, 0.45, 0.45)
        windows(P, -21.0, 8.0, s * (H.half(0) - 2.57), ZA + 3.8, 12, 0.45, 0.45)
        if detail:
            rail(P, [(-25.0, s * (H.half(0) - 0.2), ZA), (24.0, s * (H.half(0) - 0.2), ZA)], 1.05, every=3.0)
            rail(P, [(-22.0, s * (H.half(0) - 1.6), ZA + 2.5), (12.0, s * (H.half(0) - 1.6), ZA + 2.5)], 1.05, every=3.0)
            rail(P, [(21.2, s * 8.6, ZA + 5.12), (13.4, s * 8.6, ZA + 5.12)], 1.0, canvas='canvas_wt')
    if detail:
        rail(P, [(21.2, -8.6, ZA + 5.12), (21.2, 8.6, ZA + 5.12)], 1.0, canvas='canvas_wt')
    # the funnel (tall, plain black, raked a little) and the cowls round it
    tops = [funnel(P, -1.5, ZA + 4.9, 31.0, 2.15, 'funnel', oval=1.25, rake=1.3, band=0.0, ribs=1, casing=1.4, key_casing='upper')]
    for x, y, h in ((5.0, 2.6, 4.4), (-6.5, 2.8, 3.8), (-12.0, 2.6, 3.0), (9.5, 0.0, 3.2)):
        for s in ((1, -1) if y else (1,)):
            cowl(P, (x, s * y, ZA + 4.9), h, 0.6, yaw=0.2 * s)
    # boats: two a side on the boat deck under radial davits
    for s in (1, -1):
        for x in (-5.5, -15.5):
            boat(P, (x, s * (H.half(x) - 1.3), ZA + 3.5), 8.6)
            if detail:
                davits(P, x - 3.2, x + 3.2, H.half(x) - 2.2, ZA + 2.5, 3.2, 1.0, 'upper', s=s)
    # masts with their houses, paired derricks, hatches
    mts = []
    for xm, zt in ((40.5, 37.0), (-41.0, 36.0)):
        zb = dz(xm)
        P.box((xm, 0, zb + 1.25), (5.2, 6.0, 2.5), 'upper')
        for s in (1, -1):
            windows(P, xm - 1.6, xm + 1.6, s * 3.02, zb + 1.4, 2, 0.45, 0.45)
            cowl(P, (xm + 0.8, s * 2.2, zb + 2.5), 2.0, 0.36, yaw=0.0)
        m = mast(P, xm, zb + 2.5, zt, 0.42, 'mast', rake=0.9, tops=[(zb + 15.5, 0.7, 0.3)], pole=0.5)
        mts.append(m)
        for d in (1, -1):                                                           # a derrick forward and aft of the mast
            foot = m(zb + 3.6) + Vector((d * 0.6, 0, 0))
            head = foot + Vector((d * 9.5, 0, 9.0))
            P.cyl(foot, head, 0.2, 'mast', n=6, r2=0.12)
            rig(P, m(zb + 15.5), head)
            rig(P, head, head + Vector((0, 0, -6.0)), 'rope', 0.04)
            P.box((xm + d * 9.5, 0, zb + 0.45), (7.0, 6.4, 0.9), 'canvas')         # the hatch under it (tarpaulin)
            P.box((xm + d * 9.5, 0, zb + 0.2), (7.4, 6.8, 0.4), 'iron2')
        for s in (1, -1):
            for dx in (-2.6, -1.2, 1.2):
                rig(P, m(zb + 15.6), (xm + dx, s * (H.half(xm) - 0.3), zb), w=0.045)
    stem = Vector((H.ends(H.top)[1] - 0.2, 0, fo(74)))
    stern = Vector((H.ends(H.top)[0] + 0.6, 0, dz(-74) + 2.3))
    rig(P, mts[0](36.5), stem)
    rig(P, mts[0](36.5), mts[1](35.5), w=0.035)
    rig(P, mts[1](35.5), stern)
    # the poop house with a boat on top, the forecastle's windlass, bulwarks along the well decks
    P.box((-61.0, 0, dz(-61) + 2.3 + 1.1), (11.0, 8.0, 2.2), 'upper')
    P.box((-61.0, 0, dz(-61) + 4.56), (12.0, 9.0, 0.12), 'deckc')
    for s in (1, -1):
        windows(P, -65.5, -56.5, s * 4.02, dz(-61) + 3.5, 4, 0.45, 0.45)
    boat(P, (-61.0, 0, dz(-61) + 5.3), 7.5)
    P.box((64.0, 0, fo(64) + 0.5), (2.4, 3.4, 1.0), 'iron2')
    P.cyl((66.5, 0, fo(66)), (66.5, 0, fo(66) + 1.0), 0.5, 'iron2', n=8)
    hs = lambda x, z, s: Vector((x, s * H.side(x, z), z))
    for s in (1, -1):
        for x0, x1 in ((26.0, 53.0), (-52.0, -27.0)):                              # the bulwarks of the well decks
            pts = H.edge(x0, x1, 3.0, s, inset=0.02)
            for a, b in zip(pts, pts[1:]):
                Ph.face([a, b, b + Vector((0, 0, 1.15)), a + Vector((0, 0, 1.15))], 'hull')
        if detail:
            rail(P, [p + Vector((0, 0, 2.4)) for p in H.edge(53.5, 73.5, 2.5, s)], 1.0)
            rail(P, [p + Vector((0, 0, 2.3)) for p in H.edge(-73.0, -52.5, 2.5, s)], 1.0)
        nrm = H.yaw(71.5, 6.0, s)
        Ph.disc(hs(71.5, 6.0, s) + nrm * 0.05, 0.38, nrm, 'dark', n=8, oval=0.7)
        anchor(Ph, (70.2, s * (H.side(70.2, 5.0) + 0.05), 4.0), s, size=1.3)
    if detail:
        H.ports(Ph, [i * 3.0 - 66 for i in range(46)], 0, 0.17, zfun=lambda x: dz(x) - 1.5, brass=None)
        H.ports(Ph, [i * 3.0 - 24 for i in range(17)], D + 1.3, 0.17)
    P.rod(stern, stern + Vector((-1.4, 0, 5.0)), 0.12, 'mast')
    P.rod(stem, stem + Vector((0.3, 0, 3.0)), 0.1, 'mast')
    if dressed:
        dress_ship(P, [stem + Vector((0.2, 0, 2.8)), mts[0](37.0), mts[1](36.0), stern + Vector((-1.3, 0, 4.8))], every=2.0, size=1.2)
    Ph.finish()
    P.finish()
    vk = dict(length=149.0, beam=17.7, deck_z=D, funnel_tops=[list(t) for t in tops], hull=Ph.ob.name, body=P.ob.name,
              mast_tops=[list(mts[0](37.0)), list(mts[1](36.0))], bridge=[17.3, 0.0, ZA + 5.12], bow=list(stem), stern=list(stern),
              bitts=[[68.0, 0.0, fo(68)], [-68.0, 0.0, dz(-68) + 2.3]])
    fl = [('ensign', tuple(stern + Vector((-1.35, 0, 4.9))), 4.4, 'us', 48)]
    return _ship_done(root, vk, mats, smoke, tops, wind, 2.0, 60.0, flags, fl)


# ------------------------------------------------------------------ 11. a Panamax container ship, 1999
MODERN_LV = [LV(-1.0, 0.86, xb=-9.0, xs=10.0, pb=3.0, ps=2.0, tw=0.0), LV(-0.62, 0.99, xb=2.0, xs=5.0, pb=3.2, ps=2.4),
             LV(-0.2, 1.0, xb=-5.0, xs=2.0, pb=3.0, ps=2.6, qs=1.4), LV(0.0, 1.0, xb=-5.5, xs=0.5, pb=3.0, ps=3.0, qs=2.0, tw=0.5),
             LV(0.08, 1.0, xb=-5.4, xs=0.4, pb=3.0, ps=3.0, qs=2.0, tw=0.55),
             LV(0.6, 1.0, xb=-2.5, xs=0.0, pb=3.2, ps=3.2, qs=2.0, tw=0.72), LV(1.0, 1.0, xb=0.0, xs=0.0, pb=3.6, ps=3.4, qs=2.0, tw=0.8)]


def panamax(name='panamax', loc=(0, 0, 0), yaw=0.0, flag_kind='panama', smoke=0.3, wear=0.5, wind=(-1.0, 0.12), seed=7,
            hull='hull_blue', load=1.0, detail=1, over=None):
    """a 1990s Panamax container ship: 289.5 m x 32.2 m (the old locks' limit was 294.1 x 32.3), bulbous bow, transom
    stern, the house and funnel aft, thirteen-across container stacks (load 0..1 = how full). flag_kind: the ensign at
    the stern ('panama', 'us', 'none')."""
    o = dict(hull=hull, boot='antifoul', bottom='antifoul', upper='white', funnel='buff', mast='white', deckc='deck_steel')
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'panamax', mats)
    H = Hull(289.5, 32.2, 9.5, 11.0, MODERN_LV, eb=0.2, es=0.16, sheer=(0.0, 0.0), n=30)
    D = H.D
    Ph = Part(name + '_hull', mats, root)
    H.build(Ph, deck='deckc')
    H.block(Ph, 118.0, 144.6, D, D + 3.2, 'hull', key_top='deckc')                # the forecastle
    for s in (1, -1):                                                              # bulwark / hatch coaming line
        pts = H.edge(-140, 118, 6.0, s, inset=0.02)
        for a, b in zip(pts, pts[1:]):
            Ph.face([a, b, b + Vector((0, 0, 1.2)), a + Vector((0, 0, 1.2))], 'hull')
    P = Part(name + '_body', mats, root)
    # the house aft: seven tiers, bridge wings to the full beam, the funnel behind
    hx = -103.0
    for i in range(7):
        w = 30.0 if i < 2 else (25.0 if i < 6 else 20.0)
        P.box((hx, 0, D + 1.45 + 2.9 * i), (14.0 if i < 6 else 11.0, w, 2.9), 'upper')
        if i:
            for s in (1, -1):
                windows(P, hx - 6.0, hx + 6.0, s * (w / 2 + 0.02), D + 1.6 + 2.9 * i, 8, 0.7, 0.9)
            windows(P, -w / 2 + 1.5, w / 2 - 1.5, hx + (7.02 if i < 6 else 5.52), D + 1.7 + 2.9 * i, 10 if i < 6 else 12, 0.9 if i < 6 else 1.2, 0.9 if i < 6 else 1.2, axis='y')
    ZT = D + 2.9 * 6
    P.box((hx + 1.5, 0, ZT + 0.1), (6.0, 32.2, 0.2), 'upper')                      # the bridge wings
    P.box((hx, 0, ZT + 2.95), (12.0, 21.0, 0.15), 'upper')
    m = mast(P, hx - 1.0, ZT + 3.0, ZT + 12.0, 0.35, 'mast', yards=[(ZT + 8.5, 3.5)], tops=[(ZT + 6.0, 1.0, 0.3)])
    P.box((hx - 1.0, 0, ZT + 6.9), (0.5, 2.4, 0.5), 'upper')                       # the radar scanner
    tops = [funnel(P, hx - 13.0, D + 6.0, D + 27.0, 3.0, 'funnel', oval=1.5, band=0.14, ribs=0, pipe=False)]
    P.box((hx - 13.0, 0, D + 3.0), (10.0, 12.0, 6.0), 'upper')
    for s in (1, -1):                                                              # the lifeboats (orange) in gravity davits
        P.box((hx - 2.0, s * 14.2, D + 9.8), (7.6, 2.6, 2.5), 'ember_matte')
        P.box((hx - 2.0, s * 13.0, D + 8.0), (8.4, 0.3, 4.2), 'upper')
    # the foremast and the mooring gear forward, the stern mooring deck
    fm = mast(P, 128.0, D + 3.2, D + 15.5, 0.3, 'mast', yards=[(D + 12.0, 2.5)])
    P.box((126.0, 0, D + 3.8), (3.0, 12.0, 1.2), 'iron2')
    for s in (1, -1):
        anchor(Ph, (139.0, s * (H.side(139.0, 6.0) + 0.05), 5.0), s, size=2.2)
        P.cyl((122.0, s * 5.0, D + 3.2), (122.0, s * 5.0, D + 4.2), 0.7, 'iron2', n=8)
    # the containers: 40-foot boxes, thirteen across, stepped tiers
    rp = random.Random(seed)
    cl, cw, ch = 12.19, 2.44, 2.59
    bays = []
    x = 112.0
    while x - cl > hx + 10.0:
        bays.append(x - cl / 2)
        x -= cl + (0.6 if len(bays) % 2 else 1.6)
    for x in [hx - 26.0 - i * (cl + 0.6) for i in range(1)]:
        bays.append(x)
    nb = len(bays)
    for bi, xb in enumerate(bays):
        f = bi / max(1, nb - 1)
        tiers = max(1, int(round((3.0 + 2.6 * math.sin(PI * min(1.0, f * 1.15 + 0.08)) + rp.uniform(-0.6, 0.6)) * load)))
        if xb > 100:
            tiers = min(tiers, 2)
        if xb < hx:
            tiers = min(tiers, 3)
        across = int(min(13, (H.half(xb) * 2 - 0.6) // cw))
        for r_ in range(across):
            y = (r_ - (across - 1) / 2) * cw
            tt = tiers - (1 if (r_ in (0, across - 1) and rp.random() < 0.5) else 0) - (1 if rp.random() < 0.12 else 0)
            for t in range(max(0, tt)):
                P.box((xb, y, D + 1.3 + ch / 2 + t * ch), (cl - 0.08, cw - 0.06, ch - 0.04), 'cont%d' % rp.randrange(len(CONTAINER_COLS)))
        P.box((xb, 0, D + 0.65), (cl + 0.3, min(31.0, H.half(xb) * 2 - 0.4), 1.3), 'iron2')   # the hatch cover
    hs = lambda x, z, s: Vector((x, s * H.side(x, z), z))
    for s in (1, -1):
        nrm = H.yaw(0, 4.0, s)
        if detail:
            rail(P, [p + Vector((0, 0, 3.2)) for p in H.edge(119, 143, 4.0, s)], 1.1, every=4.0)
    stern = Vector((H.ends(H.top)[0] + 0.5, 0, D))
    P.rod(stern, stern + Vector((-1.0, 0, 6.0)), 0.16, 'mast')
    Ph.finish()
    P.finish()
    vk = dict(length=289.5, beam=32.2, deck_z=D, funnel_tops=[list(t) for t in tops], hull=Ph.ob.name, body=P.ob.name,
              bridge=[hx + 1.5, 0.0, ZT + 0.2], stern=list(stern), mast_tops=[list(m(ZT + 12.0)), list(fm(D + 15.5))])
    fl = [] if flag_kind == 'none' else [('ensign', tuple(stern + Vector((-0.95, 0, 5.9))), 5.0, flag_kind, 50)]
    return _ship_done(root, vk, mats, smoke, tops, wind, 2.6, 70.0, bool(fl), fl)


SPECS['ember_matte'] = dict(col='#d2602a', blot=0.06, soot=0.2)


# ------------------------------------------------------------------ 12. a ship's steam launch with a crew, 1912
def launch(name='launch', loc=(0, 0, 0), yaw=0.0, crew=8, kind='marines', flags=True, smoke=0.5, wear=0.4, wind=(-1.0, 0.12),
           awning=True, hull='white', over=None):
    """a 40-foot navy steam launch (steam cutter) of about 1912: 12.2 m, an open boat with a brass-banded funnel and a
    boiler casing amidships, an awning aft, an ensign at the stern. crew = seated passengers (kind 'marines' khaki with
    campaign hats, or 'sailors' in whites) plus a coxswain at the tiller, a bowman with a boathook and an engineer.
    crew=0 builds it empty; vk['seats'] lists the seat points for cards."""
    o = dict(hull=hull, boot='antifoul', bottom='antifoul', deckc='wood_lt')
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'launch', mats)
    lv = [LV(-1.0, 0.25, xb=-1.2, xs=1.0, pb=1.6, ps=1.6), LV(-0.4, 0.8, xb=-0.15, xs=0.3, pb=1.9, ps=2.0, qs=1.3),
          LV(0.0, 0.94, xb=0.0, xs=0.1, pb=2.0, ps=2.2, qs=1.6), LV(0.12, 0.96, xb=0.0, xs=0.08, pb=2.0, ps=2.2, qs=1.7),
          LV(1.0, 1.0, xb=0.1, xs=0.0, pb=2.2, ps=2.4, qs=2.0)]
    H = Hull(12.2, 2.95, 0.95, 0.75, lv, eb=0.42, es=0.3, sheer=(0.32, 0.12), n=18)
    D = H.D
    P = Part(name + '_hull', mats, root)
    # an open boat: build the shell, then a floor a little under the gunwale and the thwarts
    H.build(P, deck='deckc')
    H.strake(P, -6.0, 6.2, 0, 0.1, 'mahog', out=0.03, step=0.6, zfun=lambda x: H.deck_z(x) - 0.12)   # the rubbing strake
    P.box((0.3, 0, D + 0.02), (9.6, 2.0, 0.04), 'dark')                           # the well (reads as depth)
    for s in (1, -1):                                                              # side benches aft and forward
        P.box((-3.3, s * 0.95, D + 0.16), (3.6, 0.42, 0.06), 'mahog')
        P.box((3.0, s * 0.85, D + 0.16), (2.4, 0.4, 0.06), 'mahog')
    P.box((-5.3, 0, D + 0.16), (0.5, 1.6, 0.06), 'mahog')
    # the boiler casing, funnel, engine box
    P.cyl((0.6, 0, D - 0.2), (0.6, 0, D + 0.75), 0.52, 'iron_plain', n=10)
    P.cyl((0.6, 0, D + 0.75), (0.6, 0, D + 0.9), 0.52, 'brass', n=10, r2=0.3)
    top = funnel(P, 0.6, D + 0.85, D + 2.75, 0.2, 'brass_f', n=10, band=0.12, ribs=1, pipe=False)
    P.box((-0.7, 0, D + 0.3), (1.2, 0.8, 0.7), 'mahog')
    P.cyl((-0.7, 0.2, D + 0.65), (-0.7, 0.2, D + 1.0), 0.07, 'brass', n=6)
    # the tiller and rudder head, the stem post, a small bow flagstaff
    P.rod((-5.9, 0, D + 0.35), (-5.0, 0, D + 0.75), 0.05, 'mahog')
    P.rod((6.0, 0, H.deck_z(6.0)), (6.05, 0, H.deck_z(6.0) + 0.9), 0.04, 'mahog')
    P.rod((-6.0, 0, H.deck_z(-6.0)), (-6.25, 0, H.deck_z(-6.0) + 1.7), 0.045, 'mahog')
    seats = []
    if awning:                                                                      # the awning on stanchions over the stern sheets
        za = D + 1.85
        for s in (1, -1):
            for x in (-5.2, -3.4, -1.6):
                P.rod((x, s * 1.2, D + 0.1), (x, s * 1.15, za), 0.035, 'brass')
        P.loft([[(-5.5, -1.3, za), (-5.5, 0, za + 0.16), (-5.5, 1.3, za)], [(-1.3, -1.3, za), (-1.3, 0, za + 0.16), (-1.3, 1.3, za)]], 'canvas_wt', False, False)
    for s in (1, -1):
        for x in (-4.6, -3.8, -3.0, -2.2):
            seats.append([x, s * 0.95, D + 0.19, -s * PI / 2])
        for x in (2.2, 3.0, 3.8):
            seats.append([x, s * 0.85, D + 0.19, -s * PI / 2])
    C = Part(name + '_crew', mats, root)
    if crew:
        cols = dict(top='crew_khaki', legs='crew_khaki', hat='crew_khaki') if kind == 'marines' else dict(top='crew_white', legs='crew_white', hat='crew_white')
        rp = random.Random(zlib.crc32(name.encode()))
        order = list(range(len(seats)))
        rp.shuffle(order)
        for i in sorted(order[:crew]):
            x, y, z, a = seats[i]
            with C.at((x, y, z - 0.5 * 0.95), None):
                figure(C, (0, 0, 0), 1.72 * rp.uniform(0.95, 1.03), seated=True, yaw=a, **cols)
        figure(C, (-5.35, 0.0, D + 0.05), 1.74, top='crew_white', legs='crew_white', hat='crew_white', yaw=0.0)        # the coxswain
        figure(C, (5.0, 0.0, D + 0.05), 1.72, top='crew_white', legs='crew_white', hat='crew_white', yaw=0.2, arm=1.2)   # the bowman
        C.rod((5.3, 0.27, D + 1.0), (6.6, 0.4, D + 2.6), 0.035, 'mahog')              # his boathook
        figure(C, (-0.1, -0.55, D - 0.25), 1.7, top='crew_dark', legs='crew_dark', hat='crew_white', yaw=0.6)       # the engineer
    P.finish()
    cr = C.finish()
    vk = dict(length=12.2, beam=2.95, deck_z=D, funnel_tops=[list(top)], hull=P.ob.name, crew=cr.name, seats=seats,
              coxswain=[-5.35, 0.0, D + 0.05], bowman=[5.0, 0.0, D + 0.05])
    fl = [('ensign', (-6.24, 0, H.deck_z(-6.0) + 1.68), 1.25, 'us', 48)]
    return _ship_done(root, vk, mats, smoke, [top], wind, 0.22, 7.0, flags, fl)


SPECS['brass_f'] = dict(col='#b08d3f', rough=0.3, spec=0.6, blot=0.05, soot=0.3)


# ================================================================== rail kit: axles, trucks, rolling and posing
SPECS['letter'] = dict(col='#d8d2c0', blot=0.0, facet=0.0)
SPECS['tank'] = dict(col='#262626', rough=0.45, spec=0.35, rust=0.3, soot=0.15, chips=0.2, chip_col='#5a3a2a', blot=0.1, **PLATE_SM)
SPECS['cabc'] = dict(col='#272a28', rough=0.5, spec=0.3, rust=0.2, soot=0.2, chips=0.25, chip_col='#6a5a48', blot=0.1, planks=(0.11, 2.4), vertical=True)
SPECS['roof'] = dict(col='#2b2826', blot=0.14, soot=0.3, rough=0.95)


def axle(name, mats, parent, loc, r, gauge=1.524, key='iron_plain', spokes=0, w=0.13, key_tyre='steel', flange=0.035):
    """a wheelset as its own object (rotation_euler.y rolls it): two flanged wheels on an axle"""
    P = Part(name, mats, parent, loc)
    yw = gauge / 2 + w / 2 - 0.03
    for s in (1, -1):
        P.wheel((0, s * yw, 0), r, w, key, spokes=spokes, key_tyre=key_tyre, tyre=0.075 if spokes else 0.0, n=18 if r > 0.6 else 14)
        P.cyl((0, s * (yw - w / 2 - 0.035), 0), (0, s * (yw - w / 2), 0), r + flange, key_tyre, n=18 if r > 0.6 else 14)
    P.cyl((0, -yw, 0), (0, yw, 0), 0.085, key, n=6)
    return P


def bogie(P, vk, name, mats, x, r=0.42, wb=1.65, gauge=1.524, key='iron_plain'):
    """an arch-bar truck drawn into P at x (side frames, journal boxes, springs, bolster) with two wheelsets"""
    for s in (1, -1):
        y = s * (gauge / 2 + 0.24)
        P.bar((x - wb / 2 - 0.28, y - 0.045, r + 0.13), (x + wb / 2 + 0.28, y + 0.045, r + 0.2), key)
        P.bar((x - 0.34, y - 0.045, r - 0.27), (x + 0.34, y + 0.045, r - 0.2), key)
        for d in (1, -1):
            P.rod((x + d * (wb / 2 - 0.1), y, r + 0.15), (x + d * 0.3, y, r - 0.23), 0.07, key)
            P.box((x + d * wb / 2, y, r), (0.27, 0.2, 0.3), key)
            P.box((x + d * wb / 2, y + s * 0.11, r), (0.2, 0.03, 0.22), 'iron2')
        P.box((x, y, r - 0.02), (0.4, 0.2, 0.34), 'iron2')
        for dz_ in (-0.1, 0.0, 0.1):
            P.box((x, y + s * 0.11, r - 0.02 + dz_), (0.42, 0.03, 0.03), key)
    P.box((x, 0, r + 0.25), (0.45, gauge + 0.55, 0.22), key)
    for d in (1, -1):
        a = axle('%s_ax%d' % (name, len(vk['axles'])), mats, P.parent, (x + d * wb / 2, 0, r), r, gauge).finish()
        vk['axles'].append([a.name, r])


def coupler(P, x, d, z=0.88, key='iron_plain'):
    """a knuckle coupler at the end x, facing d (+1 / -1)"""
    P.box((x - d * 0.3, 0, z), (0.7, 0.2, 0.2), key)
    P.box((x + d * 0.08, 0, z), (0.24, 0.34, 0.3), key)
    P.box((x + d * 0.2, 0.09, z), (0.12, 0.12, 0.26), 'iron2')


def arch_roof(P, x0, x1, hw, z, rise, key='roof', t=0.07, ang=62.0, n=8):
    """a curved (arched) roof over x0..x1, half-width hw at the eaves height z, rising `rise` to the crown"""
    a0 = R(ang)
    k = (1 - math.cos(a0))
    top = [(hw * math.sin(-a0 + 2 * a0 * i / n) / math.sin(a0), z + rise * (math.cos(-a0 + 2 * a0 * i / n) - math.cos(a0)) / k) for i in range(n + 1)]
    P.prism(top + [(y, zz - t) for y, zz in reversed(top)], key, 'yz', x0, x1)
    return top


def gable(P, x, hw, z, rise, key, t=0.06, ang=62.0, n=8):
    """the segment of wall between the eaves and an arched roof, at x"""
    a0 = R(ang)
    k = (1 - math.cos(a0))
    top = [(hw * math.sin(-a0 + 2 * a0 * i / n) / math.sin(a0), z + rise * (math.cos(-a0 + 2 * a0 * i / n) - math.cos(a0)) / k) for i in range(n + 1)]
    P.prism(top, key, 'yz', x - t / 2, x + t / 2)


def ring_rivets(P, c, r, n, key, size=0.035, axis='x'):
    for i in range(n):
        a = 2 * PI * i / n
        o = (0, r * math.cos(a), r * math.sin(a)) if axis == 'x' else (r * math.cos(a), r * math.sin(a), 0)
        P.box((c[0] + o[0], c[1] + o[1], c[2] + o[2]), (size, size, size), key)


def _store(root, vk):
    root['vk'] = json.dumps(vk, default=lambda o: list(o))


def roll(root, dist, frame=None):
    """roll a wheeled vehicle `dist` metres along its track: turns every wheelset (and a locomotive's rods; its
    tender and anything in vk['axles']). frame = a frame number to keyframe the pose on."""
    vk = info(root)
    for nm, r in vk.get('axles', []):
        ob = bpy.data.objects[nm]
        ob.rotation_euler.y = dist / r
        if frame is not None:
            ob.keyframe_insert('rotation_euler', index=1, frame=frame)
    rd = vk.get('rods')
    if rd:
        for i in range(2):
            th = dist / rd['r'] + rd['phase'][i]
            px, pz = rd['rc'] * math.cos(th), -rd['rc'] * math.sin(th)
            sr, mr, ch = (bpy.data.objects[rd[k][i]] for k in ('side', 'main', 'cross'))
            sr.location.x, sr.location.z = rd['x0'] + px, rd['zc'] + pz
            mr.location.x, mr.location.z = rd['x0'] + px, rd['zc'] + pz
            mr.rotation_euler.y = math.asin(max(-1.0, min(1.0, pz / rd['L'])))
            ch.location.x = rd['x0'] + px + math.sqrt(max(0.0, rd['L'] ** 2 - pz ** 2))
            if frame is not None:
                for o in (sr, mr, ch):
                    o.keyframe_insert('location', frame=frame)
                mr.keyframe_insert('rotation_euler', index=1, frame=frame)


def roll_keys(root, frames, dist_fn):
    """keyframe the rolling for every frame in `frames`; dist_fn(frame) = metres travelled"""
    for f in frames:
        roll(root, dist_fn(f), f)


def spin(ob, rpm=1200.0, fps=24, axis=0, f0=0):
    """endless rotation (a propeller): two keys and a linear extrapolation"""
    if isinstance(ob, str):
        ob = bpy.data.objects[ob]
    ob.rotation_euler[axis] = 0.0
    ob.keyframe_insert('rotation_euler', index=axis, frame=f0)
    ob.rotation_euler[axis] = 2 * PI * rpm / 60.0 / fps
    ob.keyframe_insert('rotation_euler', index=axis, frame=f0 + 1)
    for fc in ob.animation_data.action.fcurves:
        if fc.data_path == 'rotation_euler' and fc.array_index == axis:
            fc.extrapolation = 'LINEAR'
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    ob.rotation_euler[axis] = 0.0


def cable_between(name, mats, parent, a, b, sag=0.4, r=0.02, n=8, key_='wire'):
    """a hanging cable from a to b (points in the parent's space) with `sag` metres of droop"""
    P = Part(name, mats, parent)
    a, b = Vector(a), Vector(b)
    P.tube([a + (b - a) * (i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, key_, n=4)
    return P.finish()


# ------------------------------------------------------------------ 5. ICC / Panama Railroad Mogul (2-6-0), about 1910
def locomotive(name='loco', loc=(0, 0, 0), yaw=0.0, number='215', road='I. C. C.', gauge=1.524, tender=True, smoke=1.0, wear=0.6,
               cab=None, wind=(-1.0, 0.1), crew=0, dist=0.0, over=None):
    """An Isthmian Canal Commission 2-6-0 Mogul of 1906-10 (the dirt-train engine; Panama Railroad engines were the
    same pattern): straight stack, box headlamp, bell, sand and steam domes, slatted pilot, spoked drivers with side and
    main rods, a wooden-lined steel cab, a tender lettered with the road. Origin: the MIDDLE DRIVING AXLE on the rail
    tops; the pilot's nose is at x +6.5, the tender's rear coupler at x -12.9. gauge 1.524 = the canal's 5 ft.
    roll(root, metres) turns the wheels and works the rods; vk['stack'] = the stack top for smoke; cab = '#hex' recolours
    the cab and tender tank (default black)."""
    o = dict(pilotc='iron_plain', beam='iron2')
    if cab:
        o['cabc'] = {'col': cab}
        o['tank'] = {'col': cab}
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'loco', mats)
    vk = dict(axles=[], gauge=gauge)
    P = Part(name + '_body', mats, root)
    RD, ZC, ZB, RB = 0.71, 0.71, 2.42, 0.80                     # driver radius, axle height, boiler axis height, boiler radius
    yw = gauge / 2 + 0.035
    # ---- frame, running boards, firebox, ashpan
    for s in (1, -1):
        P.bar((-4.6, s * 0.5, 0.88), (4.9, s * 0.62, 1.12), 'iron_plain')
        P.bar((-2.55, s * 0.84, 1.6), (3.0, s * 1.42, 1.66), 'iron_plain')
        P.bar((-2.55, s * 1.39, 1.5), (3.0, s * 1.42, 1.6), 'iron_plain')
        P.rivets((-2.5, s * 1.43, 1.55), (2.95, s * 1.43, 1.55), 'iron2', every=0.22, out=(0, s, 0))
        for x in (-0.86, 0.86):                                                    # the brake hangers between the drivers
            P.box((x, s * yw, 0.5), (0.1, 0.1, 0.5), 'iron2')
    P.bar((-3.3, -0.62, 1.0), (-1.2, 0.62, 1.75), 'iron_plain')
    P.bar((-3.2, -0.5, 0.45), (-1.4, 0.5, 1.0), 'iron2')
    # ---- boiler: wagon-top barrel, smokebox, the door with its dogs and number plate
    P.cyl((-2.7, 0, ZB), (-0.9, 0, ZB), RB + 0.09, 'boiler', n=16)
    P.cyl((-0.9, 0, ZB), (-0.2, 0, ZB), RB + 0.09, 'boiler', n=16, r2=RB)
    P.cyl((-0.2, 0, ZB), (3.0, 0, ZB), RB, 'boiler', n=16)
    P.cyl((3.0, 0, ZB), (4.42, 0, ZB), RB + 0.06, 'soot', n=16)
    P.cyl((4.42, 0, ZB), (4.47, 0, ZB), RB + 0.085, 'iron_plain', n=16)
    P.cyl((4.47, 0, ZB), (4.6, 0, ZB), 0.7, 'soot', n=16, r2=0.42)
    P.cyl((4.6, 0, ZB), (4.63, 0, ZB), 0.19, 'brass', n=10)
    ring_rivets(P, (4.49, 0, ZB), 0.74, 22, 'iron2', 0.045)
    ring_rivets(P, (3.06, 0, ZB), RB + 0.07, 26, 'iron2', 0.04)
    ring_rivets(P, (4.36, 0, ZB), RB + 0.07, 26, 'iron2', 0.04)
    for zz in (-0.3, 0.3):
        P.box((4.56, -0.3, ZB + zz), (0.05, 0.9, 0.07), 'iron_plain')              # the door's hinge straps
    for x in (-2.0, -0.95, 0.35, 1.25, 2.6):
        P.ring((x, 0, ZB), (1, 0, 0), RB + (0.105 if x < -0.9 else 0.015), 0.07, 'iron_plain', n=16)
    for s in (1, -1):                                                              # hand rails and their stanchions
        P.rod((-2.5, s * (RB + 0.1), ZB + 0.38), (4.3, s * (RB + 0.1), ZB + 0.38), 0.04, 'steel')
        for x in (-1.6, 0.3, 2.2, 4.1):
            P.rod((x, s * RB * 0.9, ZB + 0.33), (x, s * (RB + 0.1), ZB + 0.38), 0.035, 'steel')
    # ---- stack, headlamp, sand dome, bell, steam dome, whistle, safety valves
    zt = ZB + RB
    P.cyl((3.72, 0, zt), (3.72, 0, zt + 0.3), 0.36, 'soot', n=12, r2=0.25)
    P.cyl((3.72, 0, zt + 0.3), (3.72, 0, zt + 1.25), 0.25, 'soot', n=12, r2=0.27)
    P.cyl((3.72, 0, zt + 1.25), (3.72, 0, zt + 1.36), 0.33, 'soot', n=12, key_cap='dark')
    stack = (3.72, 0, zt + 1.4)
    P.box((4.5, 0, zt + 0.1), (0.62, 0.5, 0.08), 'iron_plain')                     # the lamp bracket
    P.box((4.52, 0, zt + 0.46), (0.5, 0.52, 0.62), 'iron_plain')
    P.cyl((4.77, 0, zt + 0.46), (4.8, 0, zt + 0.46), 0.22, 'brass', n=12, key_cap='lamp')
    P.cyl((4.52, 0, zt + 0.77), (4.52, 0, zt + 0.92), 0.09, 'iron_plain', n=6)
    for s in (1, -1):
        P.box((4.52, s * 0.27, zt + 0.46), (0.3, 0.02, 0.4), 'dark')               # the number glasses
    P.cyl((1.95, 0, zt - 0.1), (1.95, 0, zt + 0.42), 0.37, 'boiler', n=12)
    P.cyl((1.95, 0, zt + 0.42), (1.95, 0, zt + 0.6), 0.37, 'boiler', n=12, r2=0.18)
    for s in (1, -1):
        P.tube([(1.95, s * 0.36, zt + 0.1), (1.95, s * (RB + 0.06), ZB + 0.25), (1.6, s * (RB + 0.03), ZB - 0.5), (1.2, s * 0.86, 1.3)], 0.03, 'iron_plain', n=4)
    P.cyl((0.0, 0, zt - 0.1), (0.0, 0, zt + 0.52), 0.43, 'boiler', n=12)
    P.cyl((0.0, 0, zt + 0.52), (0.0, 0, zt + 0.74), 0.43, 'boiler', n=12, r2=0.2)
    P.ring((0.0, 0, zt + 0.5), (0, 0, 1), 0.45, 0.05, 'brass', n=12)
    P.cyl((-0.55, 0.0, zt), (-0.55, 0.0, zt + 0.5), 0.05, 'brass', n=6)          # the whistle
    P.cyl((-0.55, 0.0, zt + 0.32), (-0.55, 0.0, zt + 0.5), 0.075, 'brass', n=6)
    for s in (1, -1):
        P.cyl((-1.1, s * 0.14, zt + 0.05), (-1.1, s * 0.14, zt + 0.34), 0.06, 'brass', n=6)   # the safety valves
        P.box((2.9, s * 0.3, zt + 0.32), (0.07, 0.06, 0.64), 'iron_plain')         # the bell's yoke
    P.box((2.9, 0, zt + 0.62), (0.07, 0.66, 0.06), 'iron_plain')
    P.cyl((2.9, 0, zt + 0.58), (2.9, 0, zt + 0.42), 0.09, 'brass', n=10, r2=0.17)
    P.cyl((2.9, 0, zt + 0.42), (2.9, 0, zt + 0.22), 0.17, 'brass', n=10, r2=0.23)
    # ---- cylinders, valve chests, the saddle, crosshead guides, the air pump and tank
    ym = yw + 0.33
    P.bar((2.95, -0.75, 1.05), (3.95, 0.75, ZB - RB + 0.15), 'iron_plain')
    for s in (1, -1):
        P.cyl((2.95, s * ym, ZC), (3.95, s * ym, ZC), 0.36, 'boiler', n=12)
        P.cyl((2.9, s * ym, ZC), (2.95, s * ym, ZC), 0.39, 'iron_plain', n=12)
        P.cyl((3.95, s * ym, ZC), (4.0, s * ym, ZC), 0.39, 'iron_plain', n=12)
        ring_rivets(P, (4.01, s * ym, ZC), 0.31, 8, 'steel', 0.045)
        P.bar((3.0, s * (ym - 0.3), ZC + 0.3), (3.9, s * (ym + 0.2), ZC + 0.72), 'iron_plain')    # the valve chest
        P.bar((3.1, s * (ym - 0.36), ZC + 0.72), (3.8, s * (ym + 0.26), ZC + 0.78), 'iron2')
        for dz_ in (-0.15, 0.15):
            P.bar((1.75, s * (ym - 0.05), ZC + dz_ - 0.03), (2.95, s * (ym + 0.05), ZC + dz_ + 0.03), 'steel')   # the guides
        P.bar((1.75, s * 0.6, ZC - 0.25), (1.85, s * (ym + 0.08), ZC + 0.9), 'iron_plain')       # the guide yoke
    P.cyl((0.7, 1.12, 1.68), (0.7, 1.12, 2.5), 0.17, 'iron_plain', n=10)          # the air pump (left side)
    P.cyl((0.7, 1.12, 2.5), (0.7, 1.12, 2.62), 0.2, 'brass', n=10)
    P.cyl((-1.9, -1.12, 1.36), (0.6, -1.12, 1.36), 0.2, 'iron_plain', n=10)       # the main reservoir (right side)
    # ---- the pilot beam, the slatted pilot, the front coupler, the steps
    P.bar((4.72, -1.38, 0.82), (4.98, 1.38, 1.14), 'beam')
    P.rivets((4.99, -1.3, 0.98), (4.99, 1.3, 0.98), 'iron2', every=0.26, out=(1, 0, 0))
    nose = Vector((6.45, 0, 0.13))
    for i in range(13):
        y = -1.26 + 0.21 * i
        bot = Vector((6.45 - abs(y) / 1.26 * 1.42, y * 0.97, 0.13))
        P.cyl((4.94, y, 0.86), bot, 0.045, 'pilotc', n=4, oval=1.5)
    for s in (1, -1):
        P.cyl(nose, (5.03, s * 1.22, 0.13), 0.06, 'pilotc', n=4)
    P.box((5.9, 0, 0.6), (1.1, 0.16, 0.14), 'pilotc', rot=(0, 0.35, 0))
    coupler(P, 6.25, 1, z=0.82)
    for s in (1, -1):
        P.rod((4.86, s * 1.2, 1.14), (4.86, s * 1.2, 1.85), 0.045, 'steel')        # the flag staffs
        P.box((-2.35, s * 1.42, 1.2), (0.36, 0.26, 0.04), 'iron_plain')            # the cab steps
        P.box((-2.35, s * 1.42, 0.85), (0.36, 0.26, 0.04), 'iron_plain')
        P.rod((-2.2, s * 1.53, 0.85), (-2.2, s * 1.53, 1.6), 0.03, 'iron_plain')
    # ---- the cab
    CX0, CX1, CW, CZ0, CZ1 = -4.75, -2.55, 1.44, 1.52, 3.52
    for s in (1, -1):
        P.bar((CX0, s * (CW - 0.06), CZ0), (CX1, s * CW, CZ1), 'cabc')
        for x, w in ((-3.1, 0.66), (-4.0, 0.66)):
            P.box((x, s * (CW + 0.005), 2.92), (w + 0.1, 0.03, 0.74), 'cabc')
            P.box((x, s * (CW + 0.02), 2.92), (w, 0.03, 0.64), 'glass')
        P.box((-3.55, s * (CW + 0.03), 2.5), (1.9, 0.06, 0.06), 'mahog')           # the arm rest
        P.rivets((CX0 + 0.06, s * (CW + 0.01), CZ0 + 0.08), (CX1 - 0.06, s * (CW + 0.01), CZ0 + 0.08), 'iron2', every=0.16, out=(0, s, 0))
        P.box((CX1 + 0.01, s * 1.08, 3.02), (0.04, 0.42, 0.56), 'glass')          # the front spectacles
        P.rod((CX0 + 0.05, s * (CW - 0.2), CZ0), (CX0 + 0.05, s * (CW - 0.2), CZ1), 0.06, 'cabc')
        P.rod((CX0 - 0.12, s * (CW - 0.02), CZ0 - 0.3), (CX0 - 0.12, s * (CW - 0.02), CZ0 + 1.25), 0.035, 'steel')
    P.bar((CX1 - 0.06, -CW, CZ0), (CX1, CW, CZ1), 'cabc')
    P.bar((CX0 - 0.3, -CW, CZ0 - 0.08), (CX1, CW, CZ0), 'iron_plain')
    arch_roof(P, CX0 - 0.42, CX1 + 0.25, CW + 0.16, CZ1, 0.36, 'roof')
    gable(P, CX1 - 0.03, CW, CZ1, 0.36 * 0.86, 'cabc')
    gable(P, CX0 + 0.03, CW, CZ1, 0.36 * 0.86, 'cabc')
    P.bar((CX0, -CW, CZ1 - 0.5), (CX0 + 0.06, CW, CZ1), 'cabc')
    P.box((-3.4, 0, CZ1 + 0.4), (0.7, 0.7, 0.1), 'roof')
    P.cyl((-2.75, 0, ZB), (-2.95, 0, ZB), RB + 0.05, 'soot', n=16)                 # the backhead
    P.box((-2.97, 0, 1.95), (0.04, 0.42, 0.3), 'ember')
    if crew:
        figure(P, (-3.6, -0.95, CZ0), 1.72, top='crew_dark', legs='crew_dark', hat='crew_dark', yaw=0.0)
        if crew > 1:
            figure(P, (-4.2, 0.6, CZ0), 1.7, top='crew_dark', legs='crew_dark', hat='crew_dark', yaw=0.5)
    P.finish()
    both_sides(name + '_num', number, root, -3.55, CW + 0.012, 2.06, 0.44, mats('letter'))
    label(name + '_numf', number, root, (4.64, 0, ZB), 0.2, mats('dark'), rot=(PI / 2, 0, PI / 2))
    # ---- wheels: the pilot axle, three driving axles with pins and counterweights, the rods
    pa = axle(name + '_pilot_ax', mats, root, (4.72, 0, 0.4), 0.4, gauge, spokes=10).finish()
    vk['axles'].append([pa.name, 0.4])
    RC = 0.3
    for i, x in enumerate((-1.74, 0.0, 1.74)):
        A = axle(name + '_drv%d' % i, mats, root, (x, 0, ZC), RD, gauge, spokes=14, w=0.14)
        A.cyl((RC, yw + 0.05, 0), (RC, yw + (0.42 if i == 1 else 0.26), 0), 0.065, 'steel', n=8)       # left pin (phase 0)
        A.cyl((0, -yw - 0.05, -RC), (0, -yw - (0.42 if i == 1 else 0.26), -RC), 0.065, 'steel', n=8)   # right pin (90 deg ahead)
        A.box((-0.36, yw + 0.075, 0), (0.24, 0.03, 0.86), 'iron_plain')
        A.box((0, -yw - 0.075, 0.36), (0.86, 0.03, 0.24), 'iron_plain')
        vk['axles'].append([A.finish().name, RD])
    LR = 2.25
    rods = dict(r=RD, rc=RC, zc=ZC, x0=0.0, L=LR, phase=[0.0, PI / 2], side=[], main=[], cross=[])
    for i, s in enumerate((1, -1)):
        S = Part(name + '_siderod%d' % i, mats, root, (0, s * (yw + 0.17), ZC))
        S.box((0, 0, 0), (3.48, 0.05, 0.13), 'steel')
        for x in (-1.74, 0.0, 1.74):
            S.cyl((x, -0.04, 0), (x, 0.04, 0), 0.12, 'steel', n=8)
        Mr = Part(name + '_mainrod%d' % i, mats, root, (0, s * (yw + 0.31), ZC))
        Mr.loft([[(0, -0.025, -0.08), (0, 0.025, -0.08), (0, 0.025, 0.08), (0, -0.025, 0.08)],
                 [(LR, -0.025, -0.05), (LR, 0.025, -0.05), (LR, 0.025, 0.05), (LR, -0.025, 0.05)]], 'steel')
        Mr.cyl((0, -0.04, 0), (0, 0.04, 0), 0.13, 'steel', n=8)
        C = Part(name + '_crosshead%d' % i, mats, root, (LR, s * ym, ZC))
        C.box((0, 0, 0), (0.34, 0.16, 0.42), 'steel')
        C.cyl((0.1, 0, 0), (1.2, 0, 0), 0.045, 'steel', n=6)
        rods['side'].append(S.finish().name)
        rods['main'].append(Mr.finish().name)
        rods['cross'].append(C.finish().name)
    vk['rods'] = rods
    # ---- the tender
    if tender:
        te = empty(name + '_tender', (-8.9, 0, 0), root)
        T = Part(name + '_tender_body', mats, te)
        T.bar((-3.35, -1.25, 0.95), (3.35, 1.25, 1.25), 'iron_plain')
        T.bar((-3.25, -1.42, 1.25), (3.25, 1.42, 2.75), 'tank')
        for s in (1, -1):
            for x in (-3.2, -1.95, -0.65, 0.65, 1.95, 3.2):
                T.rivets((x, s * 1.425, 1.32), (x, s * 1.425, 2.7), 'iron2', every=0.14, out=(0, s, 0))
            for zz in (1.3, 2.7):
                T.rivets((-3.2, s * 1.425, zz), (3.2, s * 1.425, zz), 'iron2', every=0.14, out=(0, s, 0))
            # the flared coal boards
            T.face([(-0.6, s * 1.42, 2.75), (3.25, s * 1.42, 2.75), (3.25, s * 1.6, 3.22), (-0.6, s * 1.6, 3.22)], 'tank')
            T.face([(-0.6, s * 1.38, 2.75), (3.25, s * 1.38, 2.75), (3.25, s * 1.56, 3.22), (-0.6, s * 1.56, 3.22)], 'soot')
            T.box((3.3, s * 1.2, 1.95), (0.12, 0.4, 1.3), 'tank')                 # the tool boxes at the front
            T.rod((-3.3, s * 1.0, 1.0), (-3.3, s * 1.0, 2.9), 0.035, 'steel')      # rear hand rails
        T.face([(-0.6, -1.42, 2.75), (-0.6, 1.42, 2.75), (-0.75, 1.6, 3.22), (-0.75, -1.6, 3.22)], 'tank')
        T.cyl((-2.2, 0, 2.75), (-2.2, 0, 2.95), 0.36, 'iron_plain', n=10)          # the water hatch
        T.box((-3.32, 0.55, 1.9), (0.05, 0.4, 1.7), 'iron_plain')                  # the rear ladder
        rp = random.Random(zlib.crc32(name.encode()))
        for i in range(11):
            T.ico((rp.uniform(-0.2, 2.9), rp.uniform(-0.9, 0.9), 2.8 + rp.uniform(0.0, 0.25)), rp.uniform(0.45, 0.7), 'coal', sq=(1.3, 1.1, 0.6),
                  rot=(rp.uniform(0, 3), rp.uniform(0, 3), rp.uniform(0, 3)))
        coupler(T, -3.75, -1)
        T.box((3.6, 0, 1.0), (0.7, 0.18, 0.1), 'iron_plain')                       # the drawbar to the engine
        T.box((3.45, 0, 1.3), (0.5, 2.3, 0.06), 'iron_plain')                      # the fall plate
        bogie(T, vk, name + '_tender', mats, -1.95, 0.42, 1.6, gauge)
        bogie(T, vk, name + '_tender', mats, 1.85, 0.42, 1.6, gauge)
        T.finish()
        both_sides(name + '_road', road, te, 0.0, 1.432, 2.05, 0.56, mats('letter'))
        vk['tender'] = te.name
        vk['coupler_rear'] = [-8.9 - 3.95, 0.0, 0.88]
    else:
        coupler(P, -5.1, -1)
        vk['coupler_rear'] = [-5.2, 0.0, 0.88]
    vk.update(stack=list(stack), length=19.4 if tender else 11.6, cab=[-3.6, 0.0, CZ0], coupler_front=[6.45, 0.0, 0.82], lamp=[4.8, 0.0, zt + 0.46])
    vk['smoke'] = ''
    if smoke:
        vk['smoke'] = plume(name + '_smoke', mats, root, stack, wind=wind, length=9.0 * float(smoke), r0=0.3, r1=1.5, rise=0.75, n=9).name
    _store(root, vk)
    roll(root, dist)
    return root


# ------------------------------------------------------------------ 6. Lidgerwood flat dirt car
def dirt_car(name='car', loc=(0, 0, 0), yaw=0.0, load=1.0, side=1, gauge=1.524, wear=0.7, seed=0, aprons=True, over=None):
    """A Lidgerwood flat (the canal's dirt car): a 10.4 m wooden flat with ONE high side board (side = +1 port / -1
    starboard); the other side is open so the unloader plough can sweep the spoil off, and steel aprons bridge the gap
    to the next car. load 0..1 heaps earth against the board (vk['load'] = its object; scale z to grow it).
    Couplers at x +-5.5."""
    mats = Mats(name, wear, over)
    root = _root(name, loc, yaw, 'dirt_car', mats)
    vk = dict(axles=[], gauge=gauge, length=11.0)
    P = Part(name + '_body', mats, root)
    L, W, ZD = 10.4, 2.8, 1.2
    P.bar((-L / 2, -W / 2, ZD - 0.07), (L / 2, W / 2, ZD), 'wood_v')                # the deck (planks across)
    for y in (-1.33, -0.45, 0.45, 1.33):
        P.bar((-L / 2, y - 0.07, ZD - 0.36), (L / 2, y + 0.07, ZD - 0.07), 'wood')  # sills
    for x in (-L / 2 + 0.07, L / 2 - 0.07):
        P.bar((x - 0.08, -W / 2, ZD - 0.36), (x + 0.08, W / 2, ZD - 0.07), 'wood')
    for s in (1, -1):
        for d in (1, -1):                                                          # truss rods and queen posts
            P.rod((d * 4.3, s * 0.9, ZD - 0.3), (d * 1.3, s * 0.9, 0.52), 0.035, 'iron_plain')
            P.box((d * 1.3, s * 0.9, 0.7), (0.1, 0.1, 0.4), 'iron_plain')
        P.rod((-1.3, s * 0.9, 0.52), (1.3, s * 0.9, 0.52), 0.035, 'iron_plain')
        for x in [-4.6 + 1.15 * i for i in range(9)]:                              # stake pockets on both sides
            P.box((x, s * (W / 2 + 0.05), ZD - 0.2), (0.16, 0.1, 0.26), 'iron2')
    y = side * (W / 2 - 0.03)
    for i in range(4):                                                              # the high side: four boards on stakes
        P.bar((-L / 2 + 0.05, y - 0.03, ZD + 0.02 + 0.245 * i), (L / 2 - 0.05, y + 0.03, ZD + 0.235 + 0.245 * i), 'wood')
    for x in [-4.6 + 1.15 * i for i in range(9)]:
        P.bar((x - 0.05, y + side * 0.03 - 0.045, ZD - 0.3), (x + 0.05, y + side * 0.03 + 0.045, ZD + 1.08), 'wood_lt')
        P.box((x, y + side * 0.085, ZD + 0.5), (0.12, 0.02, 0.05), 'iron2')
    P.bar((-L / 2, -side * (W / 2) - 0.02, ZD), (L / 2, -side * (W / 2) + 0.02, ZD + 0.09), 'iron2')   # the low lip on the open side
    if aprons:
        for d in (1, -1):
            P.box((d * (L / 2 + 0.2), 0, ZD + 0.015), (0.48, W - 0.25, 0.03), 'iron2', rot=(0, d * 0.06, 0))
    for d in (1, -1):
        coupler(P, d * (L / 2 + 0.1), d)
    P.rod((L / 2 - 0.1, -side * 1.1, ZD), (L / 2 - 0.1, -side * 1.1, ZD + 1.0), 0.035, 'iron_plain')     # the brake staff
    P.cyl((L / 2 - 0.1, -side * 1.1, ZD + 1.0), (L / 2 - 0.1, -side * 1.1, ZD + 1.03), 0.22, 'iron_plain', n=10)
    bogie(P, vk, name, mats, -3.65, 0.42, 1.6, gauge)
    bogie(P, vk, name, mats, 3.65, 0.42, 1.6, gauge)
    P.finish()
    vk['load'] = ''
    vk['deck_z'] = ZD
    if load > 0:
        Lp = Part(name + '_load', mats, root, (0, 0, ZD))
        rp = random.Random(seed * 77 + 5)
        nx, ny = 16, 7
        hmax = 1.2

        def hh(i, j):
            u, v = i / nx, j / ny
            across = (v if side > 0 else 1 - v)                                    # 0 at the open side, 1 at the board
            prof = 0.25 + 0.75 * math.sin(PI * min(1.0, across * 0.85 + 0.12)) ** 0.8
            ends = min(1.0, u * 6, (1 - u) * 6) ** 0.6
            return 0.03 + hmax * prof * ends * rp.uniform(0.72, 1.0)
        pts = [[Vector((-4.95 + 9.9 * i / nx, -1.3 + 2.6 * j / ny, hh(i, j))) for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                Lp.face([pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], 'earth' if rp.random() < 0.6 else 'earth2')
        edge = [pts[i][0] for i in range(nx + 1)] + [pts[nx][j] for j in range(1, ny + 1)] + [pts[i][ny] for i in range(nx - 1, -1, -1)] + [pts[0][j] for j in range(ny - 1, 0, -1)]
        for a, b in zip(edge, edge[1:] + edge[:1]):
            Lp.face([a, b, Vector((b.x, b.y, 0)), Vector((a.x, a.y, 0))], 'earth')
        for i in range(7):
            Lp.ico((rp.uniform(-4.3, 4.3), rp.uniform(-0.7, 0.9) * side, hmax * rp.uniform(0.55, 0.8)), rp.uniform(0.18, 0.34), 'earth2', sq=(1.2, 1.0, 0.8),
                   rot=(rp.uniform(0, 3), rp.uniform(0, 3), 0))
        lo = Lp.finish()
        lo.scale.z = load
        vk['load'] = lo.name
    _store(root, vk)
    return root


def dirt_train(name='train', loc=(0, 0, 0), yaw=0.0, cars=6, loads=None, number='215', gap=0.25, seed=1, **kw):
    """a locomotive, its tender and a string of Lidgerwood flats on a STRAIGHT track; returns (loco root, [car roots]).
    The cars are children of the loco root. For curved track place the cars yourself (each is 11.0 m over couplers)."""
    lo = locomotive(name, loc, yaw, number=number, **kw)
    x = info(lo)['coupler_rear'][0]
    out = []
    for i in range(cars):
        x -= 5.5 + gap / 2
        c = dirt_car('%s_car%d' % (name, i), (x, 0, 0), 0.0, load=(loads[i] if loads else 1.0), seed=seed + i, gauge=kw.get('gauge', 1.524))
        c.parent = lo
        out.append(c)
        x -= 5.5 + gap / 2
    return lo, out


# ------------------------------------------------------------------ 7. Bucyrus 95-ton steam shovel, about 1910
SH = dict(SX=3.4, SZ=1.55, F=(0.35, 0.25), ANG=45.0, BL=8.6, SHIP=3.9, C0=4.0, APEX=7.05)


def _sh_pts():
    a = R(SH['ANG'])
    F = Vector((SH['F'][0], 0, SH['F'][1]))
    d = Vector((math.cos(a), 0, math.sin(a)))
    return F, d, F + d * SH['BL'], F + d * SH['SHIP']


def steam_shovel(name='shovel', loc=(0, 0, 0), yaw=0.0, swing=0.0, stick=62.0, crowd=0.45, door=0.0, fill=0.0, gauge=1.524,
                 number='123', house='wood_red', smoke=1.0, wear=0.7, crew=0, wind=(-1.0, 0.1), over=None):
    """A Bucyrus 95-ton railroad steam shovel as used in the Culebra Cut: a wooden house (boiler, stack) on a steel car
    on two trucks, the A-frame at the front, a 45-degree twin-girder boom on a swing circle, the dipper stick through
    the boom on the shipper shaft, a toothed 5-yard dipper with a bottom door, hoist cables, the craneman's platform on
    the boom, jack arms. Origin: rail top, the car's centre line, x 0 about the middle; the swing axis is at x 3.4.
    Rig: shovel_pose(root, swing, stick, crowd, door, fill, frame): swing degrees (+ = to port), stick degrees below
    the horizontal (90 hangs straight down, 0 is level), crowd 0..1 (stick thrust out), door degrees open, fill 0..1
    earth in the dipper. house = the house's wood key ('wood_red', 'wood_grey', 'wood_green')."""
    o = dict(house=house)
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'shovel', mats)
    vk = dict(axles=[], gauge=gauge, length=13.0)
    P = Part(name + '_body', mats, root)
    SX, SZ = SH['SX'], SH['SZ']
    # ---- the car: deep riveted side girders, deck, trucks, jack arms
    P.bar((-7.9, -1.5, 0.82), (4.95, 1.5, 1.3), 'iron')
    for s in (1, -1):
        for zz in (0.88, 1.24):
            P.rivets((-7.85, s * 1.505, zz), (4.9, s * 1.505, zz), 'iron2', every=0.2, size=0.045, out=(0, s, 0))
        for x in [-7.5 + 1.5 * i for i in range(9)]:
            P.rivets((x, s * 1.505, 0.9), (x, s * 1.505, 1.22), 'iron2', every=0.1, size=0.04, out=(0, s, 0))
        # the jack arm and its screw jack on blocking
        P.bar((2.75, s * 1.45, 0.9), (3.15, s * 3.0, 1.2), 'iron_plain')
        P.cyl((2.95, s * 2.8, 1.35), (2.95, s * 2.8, -0.02), 0.09, 'steel', n=8)
        P.cyl((2.95, s * 2.8, 1.35), (2.95, s * 2.8, 1.45), 0.2, 'iron_plain', n=8)
        P.box((2.95, s * 2.8, -0.08), (0.7, 0.7, 0.14), 'wood')
        P.box((2.95, s * 2.8, -0.21), (0.9, 0.5, 0.14), 'wood_lt')
        P.rod((2.95, s * 1.5, 1.25), (2.95, s * 2.9, 2.6), 0.05, 'iron_plain')       # the jack arm's brace up to the A-frame foot
    P.bar((-7.9, -1.48, 1.3), (4.95, 1.48, 1.36), 'wood_v')
    coupler(P, -8.1, -1)
    coupler(P, 5.15, 1)
    bogie(P, vk, name, mats, -5.3, 0.42, 1.7, gauge)
    bogie(P, vk, name, mats, 1.7, 0.42, 1.7, gauge)
    # ---- the house: boards, windows, a sliding door, arched roof, the open front with the hoist machinery
    HX0, HX1, HW, HZ0, HZ1 = -7.5, 0.5, 1.5, 1.36, 4.2
    for s in (1, -1):
        P.bar((HX0, s * (HW - 0.06), HZ0), (HX1, s * HW, HZ1), 'house')
        for x in (-6.3, -2.2, -0.6):
            P.box((x, s * (HW + 0.01), 3.2), (0.86, 0.04, 0.96), 'white')
            P.box((x, s * (HW + 0.03), 3.2), (0.7, 0.03, 0.8), 'glass')
            P.box((x, s * (HW + 0.04), 3.2), (0.04, 0.03, 0.8), 'white')
        P.box((-4.25, s * (HW + 0.03), 2.75), (1.5, 0.05, 2.5), 'house')            # the sliding door
        P.box((-4.25, s * (HW + 0.05), 4.02), (3.2, 0.04, 0.06), 'iron_plain')
        P.rod((HX1, s * (HW - 0.1), HZ0), (HX1, s * (HW - 0.1), HZ1), 0.14, 'house')
    P.bar((HX0, -HW, HZ0), (HX0 + 0.06, HW, HZ1), 'house')
    arch_roof(P, HX0 - 0.3, HX1 + 0.9, HW + 0.2, HZ1, 0.5, 'roof')
    gable(P, HX0 + 0.03, HW, HZ1, 0.43, 'house')
    gable(P, HX1 - 0.03, HW, HZ1, 0.43, 'house')
    P.bar((HX1 - 0.06, -HW, 3.3), (HX1, HW, HZ1), 'house')
    P.bar((HX0 - 0.42, -1.3, HZ0), (HX0, 1.3, 2.5), 'iron')                         # the coal bunker / water tank on the tail
    for i in range(5):
        P.ico((HX0 - 0.2, -0.9 + 0.45 * i, 2.5), 0.3, 'coal', sq=(0.7, 1, 0.6))
    P.cyl((-5.7, 0, HZ1 + 0.3), (-5.7, 0, HZ1 + 2.7), 0.3, 'soot', n=12)            # the stack
    P.cyl((-5.7, 0, HZ1 + 2.7), (-5.7, 0, HZ1 + 2.82), 0.37, 'soot', n=12, key_cap='dark')
    P.cyl((-5.7, 0, HZ1 + 0.25), (-5.7, 0, HZ1 + 0.6), 0.45, 'iron_plain', n=12, r2=0.31)
    stack = (-5.7, 0, HZ1 + 2.85)
    P.cyl((-4.9, 0.5, HZ1 + 0.3), (-4.9, 0.5, HZ1 + 1.2), 0.07, 'iron_plain', n=6)  # the exhaust
    P.cyl((-6.4, -0.4, HZ1 + 0.3), (-6.4, -0.4, HZ1 + 0.8), 0.05, 'brass', n=6)     # the whistle
    P.cyl((-5.7, 0, HZ0), (-5.7, 0, HZ1 - 0.2), 0.95, 'boiler', n=12)               # the boiler inside
    # the hoist engine on the open front deck
    P.cyl((0.9, -0.75, 2.05), (0.9, 0.75, 2.05), 0.46, 'iron_plain', n=12)
    P.cyl((0.9, -0.5, 2.05), (0.9, 0.5, 2.05), 0.5, 'wire', n=12)
    for s in (1, -1):
        P.cyl((0.9, s * 0.8, 2.05), (0.9, s * 0.88, 2.05), 0.82, 'iron2', n=18)
        P.box((0.9, s * 0.95, 1.7), (0.5, 0.2, 0.7), 'iron_plain')
        P.cyl((-0.1, s * 0.95, 2.1), (0.7, s * 0.95, 1.85), 0.17, 'boiler', n=8)
    for y in (-0.35, -0.1, 0.15):
        P.rod((1.7, y, 1.36), (1.85, y, 2.5), 0.035, 'steel')                        # the engineer's levers
    # ---- the A-frame: two legs to the head over the swing axis, back stays to the house tail
    apex = Vector((SX, 0, SZ + SH['APEX']))
    for s in (1, -1):
        P.cyl((0.75, s * 1.45, 1.3), apex + Vector((0, s * 0.12, 0)), 0.14, 'iron', n=6, oval=1.4)
        P.rivets(Vector((0.75, s * 1.52, 1.5)), apex + Vector((0, s * 0.2, -0.2)), 'iron2', every=0.3, size=0.04, out=(0, s, 0))
        rig(P, apex, (-7.2, s * 1.35, HZ1 + 0.1), 'iron_plain', 0.06)
        P.rod((0.75 + 1.1, s * 0.98, 1.3 + 2.95), (0.75 + 1.1, -s * 0.98, 1.3 + 2.95), 0.09, 'iron') if s > 0 else None
    P.cyl(apex + Vector((0, -0.3, 0)), apex + Vector((0, 0.3, 0)), 0.2, 'iron_plain', n=8)
    P.cyl((SX, 0, 1.3), (SX, 0, SZ), 1.45, 'iron', n=18)                              # the swing circle's bed
    ring_rivets(P, (SX, 0, SZ - 0.1), 1.46, 30, 'iron2', 0.045, axis='z')
    if crew:
        figure(P, (1.9, 0.75, 1.36), 1.72, top='crew_dark', legs='crew_dark', hat='crew_khaki', yaw=0.1, arm=1.1)
    P.finish()
    both_sides(name + '_name', 'BUCYRUS', root, -2.9, HW + 0.07, 2.1, 0.36, mats('letter'))
    both_sides(name + '_num', number, root, -6.3, HW + 0.07, 2.1, 0.4, mats('letter'))
    # ---- the swinging part: turntable, boom, platform
    sw = empty(name + '_swing', (SX, 0, SZ), root)
    F, d, T, S = _sh_pts()
    B = Part(name + '_boom', mats, sw)
    B.cyl((0, 0, 0), (0, 0, 0.14), 1.32, 'iron_plain', n=18)
    B.bar((-0.2, -0.6, 0.14), (0.9, 0.6, 0.5), 'iron')
    with B.at(F, (0, -R(SH['ANG']), 0)):
        BL = SH['BL']
        for s in (1, -1):
            B.prism([(0, -0.24), (BL * 0.45, -0.62), (BL, -0.2), (BL, 0.2), (BL * 0.45, 0.3), (0, 0.24)], 'iron', 'xz', s * 0.42 - 0.035, s * 0.42 + 0.035)
            for (x0, z0), (x1, z1) in (((0.1, 0.2), (BL * 0.45, 0.26)), ((BL * 0.45, 0.26), (BL - 0.1, 0.16)), ((0.1, -0.2), (BL * 0.45, -0.57)), ((BL * 0.45, -0.57), (BL - 0.1, -0.16))):
                B.rivets((x0, s * 0.46, z0), (x1, s * 0.46, z1), 'iron2', every=0.19, size=0.04, out=(0, s, 0))
            B.cyl((SH['SHIP'], s * 0.47, -0.05), (SH['SHIP'], s * 0.58, -0.05), 0.5, 'iron2', n=16)        # the shipper shaft gears
            B.cyl((BL - 0.25, s * 0.3, 0), (BL - 0.25, s * 0.4, 0), 0.46, 'iron2', n=14)                    # tip sheaves
        for x in (0.5, 1.6, 2.7, 5.4, 6.6, 7.8):
            B.box((x, 0, 0.22 if x < 5 else 0.14), (0.12, 0.84, 0.06), 'iron')
        B.cyl((BL - 0.25, -0.42, 0), (BL - 0.25, 0.42, 0), 0.07, 'steel', n=6)
        B.cyl((SH['SHIP'], -0.6, -0.05), (SH['SHIP'], 0.6, -0.05), 0.09, 'steel', n=6)
        B.box((SH['SHIP'] - 0.9, 0, 0.5), (1.1, 0.7, 0.5), 'iron_plain')               # the crowding engine on the boom
        B.cyl((SH['SHIP'] - 1.2, -0.5, 0.62), (SH['SHIP'] - 0.6, -0.5, 0.62), 0.15, 'boiler', n=8)
        rig(B, (0.4, 0.2, 0.3), (BL - 0.3, 0.2, 0.3), 'wire', 0.05)                    # the hoist line up the boom
    for s in (1, -1):
        rig(B, T + Vector((-0.2, s * 0.4, 0.1)), (0, s * 0.15, SH['APEX']), 'iron_plain', 0.06)      # boom suspension to the A-frame head
    # the craneman's platform on the port side of the boom
    pc = F + d * 2.1 + Vector((0.25, 0.98, -0.45))
    B.box(pc, (1.5, 1.0, 0.06), 'wood')
    B.rod(pc + Vector((0.6, -0.5, 0)), F + d * 3.2 + Vector((0, 0.45, 0)), 0.05, 'iron_plain')
    B.rod(pc + Vector((-0.6, -0.5, 0)), F + d * 1.2 + Vector((0, 0.45, 0)), 0.05, 'iron_plain')
    rail(B, [pc + Vector((-0.75, 0.5, 0)), pc + Vector((0.75, 0.5, 0)), pc + Vector((0.75, -0.3, 0))], 0.95, 'iron_plain', every=0.75)
    B.box(pc + Vector((-0.45, 0.1, 0.25)), (0.35, 0.4, 0.45), 'wood_lt')
    for y in (-0.2, 0.0):
        B.rod(pc + Vector((0.2, y, 0)), pc + Vector((0.35, y, 0.9)), 0.03, 'steel')
    if crew > 1:
        figure(B, pc + Vector((0.0, 0.1, 0.03)), 1.7, top='crew_dark', legs='crew_dark', hat='crew_khaki', yaw=0.2, arm=1.0)
    B.finish()
    # the hoist cable from the tip sheave to the dipper's bail (re-aimed by shovel_pose)
    Cb = Part(name + '_cable', mats, sw, T + d * -0.25)
    Cb.box((0.5, 0, 0), (1.0, 0.3, 0.05), 'wire')
    cb = Cb.finish()
    # ---- the dipper stick and the dipper
    piv = empty(name + '_stickpivot', S + Vector((0, 0, -0.05)), sw)
    C0 = SH['C0']
    St = Part(name + '_stick', mats, piv)
    St.bar((C0 - 5.9, -0.17, -0.2), (C0 - 0.5, 0.17, 0.2), 'wood')
    for x in [C0 - 5.6 + 0.85 * i for i in range(7)]:
        St.box((x, 0, 0), (0.1, 0.38, 0.44), 'iron2')
    St.bar((C0 - 5.8, -0.08, -0.27), (C0 - 0.9, 0.08, -0.2), 'steel')                 # the rack under the stick
    for i in range(40):
        St.box((C0 - 5.75 + 0.12 * i, 0, -0.29), (0.05, 0.16, 0.05), 'steel')
    DX = C0 + 0.1
    bot = [(DX - 0.68, -0.78, -0.65), (DX + 0.68, -0.78, -0.65), (DX + 0.68, 0.78, -0.65), (DX - 0.68, 0.78, -0.65)]
    top = [(DX - 0.8, -0.9, 1.25), (DX + 0.84, -0.9, 1.25), (DX + 0.84, 0.9, 1.25), (DX - 0.8, 0.9, 1.25)]
    St.loft([bot, top], 'iron', True, False)
    St.face([(DX - 0.72, -0.82, 1.12), (DX + 0.76, -0.82, 1.12), (DX + 0.76, 0.82, 1.12), (DX - 0.72, 0.82, 1.12)], 'dark')
    St.bar((DX + 0.8, -0.93, 0.95), (DX + 0.9, 0.93, 1.3), 'steel')                   # the lip
    for y in (-0.69, -0.23, 0.23, 0.69):
        St.cyl((DX + 0.85, y, 1.2), (DX + 0.93, y, 1.72), 0.12, 'steel', n=4, r2=0.035, oval=1.3)   # the teeth
    for zz in (-0.5, 0.3, 1.1):
        for s in (1, -1):
            St.rivets((DX - 0.7, s * (0.8 + (zz + 0.65) * 0.063), zz), (DX + 0.72, s * (0.8 + (zz + 0.65) * 0.063), zz), 'iron2', every=0.16, size=0.045, out=(0, s, 0))
    for s in (1, -1):
        St.box((DX - 0.45, s * 0.55, 0.35), (1.3, 0.08, 0.3), 'iron_plain', rot=(0, 0, s * 0.55))    # the stick's arms to the dipper
        St.cyl((DX + 0.1, s * 0.92, 0.85), (DX + 0.1, s * 0.5, 2.0), 0.06, 'iron_plain', n=6)      # the bail
    St.cyl((DX + 0.1, -0.55, 2.0), (DX + 0.1, 0.55, 2.0), 0.07, 'iron_plain', n=6)
    St.cyl((DX + 0.1, -0.12, 2.12), (DX + 0.1, 0.12, 2.12), 0.24, 'iron2', n=10)       # the padlock sheave
    st = St.finish()
    Dr = Part(name + '_door', mats, st, (DX - 0.68, 0, -0.65))
    Dr.box((0.7, 0, -0.04), (1.44, 1.62, 0.07), 'iron2')
    Dr.box((1.3, 0, -0.1), (0.1, 0.3, 0.1), 'steel')
    for y in (-0.5, 0.5):
        Dr.box((0.7, y, -0.09), (1.4, 0.1, 0.04), 'iron_plain')
    dr = Dr.finish()
    Fl = Part(name + '_fill', mats, st, (DX + 0.02, 0, 1.05))
    rp = random.Random(4)
    for i in range(7):
        Fl.ico((rp.uniform(-0.4, 0.4), rp.uniform(-0.5, 0.5), rp.uniform(0.0, 0.25)), rp.uniform(0.4, 0.6), 'earth' if i % 2 else 'earth2', sq=(1.1, 1.0, 0.7),
               rot=(rp.uniform(0, 3), rp.uniform(0, 3), 0))
    fl = Fl.finish()
    vk.update(swing=sw.name, pivot=piv.name, stick=st.name, door=dr.name, fill=fl.name, cable=cb.name, stack=list(stack),
              swing_axis=[SX, 0.0, SZ], engineer=[1.9, 0.75, 1.36], craneman=[SX + pc.x, pc.y, SZ + pc.z + 0.03])
    vk['smoke'] = ''
    if smoke:
        vk['smoke'] = plume(name + '_smoke', mats, root, stack, wind=wind, length=7.0 * float(smoke), r0=0.35, r1=1.5, rise=0.9, n=8, key_='steam').name
    _store(root, vk)
    shovel_pose(root, swing, stick, crowd, door, fill)
    return root


def shovel_pose(root, swing=None, stick=None, crowd=None, door=None, fill=None, frame=None):
    """pose (and with frame=, keyframe) a steam shovel. Angles in degrees; None keeps the current value.
    swing + = boom to port; stick = degrees below the horizontal; crowd 0..1; door = degrees open; fill 0..1.
    returns the dipper mouth's centre in the ROOT's space (where the earth is, for dust and spill)."""
    vk = info(root)
    cur = list(root.get('vk_pose', [0.0, 62.0, 0.45, 0.0, 0.0]))
    for i, v in enumerate((swing, stick, crowd, door, fill)):
        if v is not None:
            cur[i] = float(v)
    root['vk_pose'] = cur
    swing, stick, crowd, door, fill = cur
    O = bpy.data.objects
    sw, piv, st, dr, fl, cb = (O[vk[k]] for k in ('swing', 'pivot', 'stick', 'door', 'fill', 'cable'))
    sw.rotation_euler.z = R(swing)
    phi = R(stick)
    piv.rotation_euler.y = phi
    c = 2.5 + 2.1 * crowd
    st.location.x = c - SH['C0']
    dr.rotation_euler.y = R(door)
    f = max(0.001, fill)
    fl.scale = (min(1.0, 0.5 + f), min(1.0, 0.5 + f), f)
    F, d, T, S = _sh_pts()
    S = S + Vector((0, 0, -0.05))
    rot = lambda x, z: Vector((x * math.cos(phi) + z * math.sin(phi), 0, -x * math.sin(phi) + z * math.cos(phi)))
    bail = S + rot(c + 0.1, 2.12)
    tip = T + d * -0.25
    v = bail - tip
    cb.rotation_euler.y = math.atan2(-v.z, v.x)
    cb.scale.x = v.length
    if frame is not None:
        sw.keyframe_insert('rotation_euler', index=2, frame=frame)
        piv.keyframe_insert('rotation_euler', index=1, frame=frame)
        st.keyframe_insert('location', index=0, frame=frame)
        dr.keyframe_insert('rotation_euler', index=1, frame=frame)
        fl.keyframe_insert('scale', frame=frame)
        cb.keyframe_insert('rotation_euler', index=1, frame=frame)
        cb.keyframe_insert('scale', index=0, frame=frame)
    m = S + rot(c + 0.1, 1.25)
    a = R(swing)
    return Vector((SH['SX'] + m.x * math.cos(a), m.x * math.sin(a), SH['SZ'] + m.z))


def shovel_cycle(root, f0, dig=36, swing_t=30, dump=14, back=30, side=90.0, fps_step=2):
    """keyframe one dig - swing - dump - return cycle starting at frame f0; returns the frame it ends on.
    side = the swing angle of the dump (+ port, - starboard: where the dirt car stands)."""
    keys = [(0, 0.0, 82.0, 0.25, 0.0, 0.0), (dig * 0.5, 0.0, 55.0, 0.8, 0.0, 0.5), (dig, 0.0, 22.0, 0.75, 0.0, 1.0),
            (dig + swing_t, side, 12.0, 0.6, 0.0, 1.0), (dig + swing_t + 4, side, 12.0, 0.6, 75.0, 0.6),
            (dig + swing_t + dump, side, 12.0, 0.6, 80.0, 0.0), (dig + swing_t + dump + back * 0.6, side * 0.3, 50.0, 0.35, 10.0, 0.0),
            (dig + swing_t + dump + back, 0.0, 82.0, 0.25, 0.0, 0.0)]
    end = int(keys[-1][0])
    sm = lambda t: t * t * (3 - 2 * t)
    for f in range(0, end + 1, fps_step):
        for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
            if t0 <= f <= t1:
                u = sm((f - t0) / max(1e-6, t1 - t0))
                shovel_pose(root, *[p + (q - p) * u for p, q in zip(a, b)], frame=f0 + f)
                break
    return f0 + end


# ------------------------------------------------------------------ 8. Panama Canal towing locomotive ("mule"), 1914
def mule(name='mule', loc=(0, 0, 0), yaw=0.0, number='14', gauge=1.524, wear=0.4, colour=None, crew=0, over=None):
    """A General Electric towing locomotive of 1914: 9.75 m long, a cab at each end, the low centre section with the
    windlass drum and its fairleads, on a 5 ft gauge track with a centre rack (see mule_track). Origin: rail top,
    centre. vk['fairlead_p'] / ['fairlead_s'] = where the tow line leaves (use cable_between to the ship)."""
    o = dict(body='mule_grey')
    if colour:
        o['mule_grey'] = {'col': colour}
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'mule', mats)
    vk = dict(axles=[], gauge=gauge, length=9.75)
    P = Part(name + '_body', mats, root)
    L, W = 9.75, 2.44
    P.bar((-L / 2, -W / 2, 0.38), (L / 2, W / 2, 1.25), 'body')                     # the underframe skirt
    for s in (1, -1):
        for zz in (0.45, 1.18):
            P.rivets((-L / 2 + 0.05, s * (W / 2 + 0.005), zz), (L / 2 - 0.05, s * (W / 2 + 0.005), zz), 'iron2', every=0.17, size=0.035, out=(0, s, 0))
        for x in (-3.0, -1.0, 1.0, 3.0):
            P.box((x, s * (W / 2 + 0.01), 0.82), (0.9, 0.03, 0.5), 'grey_dk')         # the motor access doors
    for d in (1, -1):
        # the end cab: glazed all round, a flat overhanging roof, a headlamp, the buffer beam and steps
        x0, x1 = d * 2.5, d * (L / 2 - 0.12)
        P.bar((x0, -W / 2 + 0.05, 1.25), (x1, W / 2 - 0.05, 2.02), 'body')
        P.bar((x0, -W / 2 + 0.05, 2.7), (x1, W / 2 - 0.05, 2.95), 'body')
        for cx in (x0, x1):
            for s in (1, -1):
                P.bar((cx - 0.06, s * (W / 2 - 0.05) - 0.06, 2.02), (cx + 0.06, s * (W / 2 - 0.05) + 0.06, 2.7), 'body')
        P.bar((min(x0, x1) + 0.06, -W / 2 + 0.09, 2.02), (max(x0, x1) - 0.06, W / 2 - 0.09, 2.7), 'glass')
        for s in (1, -1):
            P.box(((x0 + x1) / 2, s * (W / 2 - 0.04), 2.36), (0.07, 0.04, 0.68), 'body')
            P.box(((x0 + x1) / 2 - d * 0.55, s * (W / 2 - 0.03), 1.62), (0.7, 0.03, 0.7), 'grey_dk')     # the cab door panel
        for y in (-0.42, 0.42):
            P.box((x1, y, 2.36), (0.05, 0.07, 0.68), 'body')
        P.bar((min(x0, x1) - 0.12, -W / 2 - 0.08, 2.95), (max(x0, x1) + 0.12, W / 2 + 0.08, 3.03), 'roof')
        P.cyl((x1 + d * 0.02, 0, 2.83), (x1 + d * 0.1, 0, 2.83), 0.14, 'iron_plain', n=10, key_cap='lamp')
        P.bar((d * (L / 2 - 0.02), -W / 2, 0.5), (d * (L / 2 + 0.1), W / 2, 0.95), 'grey_dk')
        coupler(P, d * (L / 2 + 0.2), d, z=0.72)
        P.cyl((d * (L / 2 - 0.6), 0.75, 3.03), (d * (L / 2 - 0.6), 0.75, 3.3), 0.13, 'brass', n=8, r2=0.2)   # the gong
        for s in (1, -1):
            P.box((d * (L / 2 - 0.35), s * (W / 2 + 0.12), 0.45), (0.5, 0.24, 0.04), 'grey_dk')
            P.rod((d * (L / 2 - 0.1), s * (W / 2 + 0.03), 1.3), (d * (L / 2 - 0.1), s * (W / 2 + 0.03), 2.6), 0.03, 'steel')
        if crew and d == 1:
            figure(P, (x0 + d * 1.2, 0.3, 1.25), 1.7, top='crew_white', legs='crew_khaki', hat='crew_khaki', yaw=0.0)
    # the centre section: motor hood, the windlass drum, fairleads
    P.bar((-2.5, -1.05, 1.25), (2.5, 1.05, 1.95), 'body')
    for s in (1, -1):
        for x in (-1.9, -1.1, 1.1, 1.9):
            for i in range(4):
                P.box((x, s * 1.055, 1.42 + 0.11 * i), (0.6, 0.02, 0.05), 'grey_dk')    # louvres
        P.rivets((-2.45, s * 1.055, 1.9), (2.45, s * 1.055, 1.9), 'iron2', every=0.17, size=0.03, out=(0, s, 0))
    P.cyl((-0.75, 0, 2.42), (0.75, 0, 2.42), 0.44, 'wire', n=14)                      # the cable on the drum
    for x in (-0.8, 0.8):
        P.cyl((x - 0.04, 0, 2.42), (x + 0.04, 0, 2.42), 0.58, 'grey_dk', n=14)
        P.box((x * 1.25, 0, 2.2), (0.16, 1.2, 0.5), 'body')
    P.box((0, 0, 1.98), (2.4, 1.5, 0.06), 'grey_dk')
    fl = {}
    for s in (1, -1):
        P.box((0, s * 1.0, 2.25), (0.5, 0.12, 0.6), 'body')
        for x in (-0.14, 0.14):
            P.cyl((x, s * 1.02, 2.1), (x, s * 1.02, 2.5), 0.07, 'steel', n=8)       # the fairlead rollers
        fl[s] = [0.0, s * 1.1, 2.3]
    for d in (1, -1):
        for dx in (-0.85, 0.85):
            a = axle('%s_ax%d' % (name, len(vk['axles'])), mats, root, (d * 3.1 + dx, 0, 0.42), 0.42, gauge).finish()
            vk['axles'].append([a.name, 0.42])
        P.cyl((d * 1.2, -0.11, 0.3), (d * 1.2, 0.11, 0.3), 0.3, 'iron2', n=14)        # the rack pinions
        for s in (1, -1):
            P.box((d * 3.1, s * (gauge / 2 + 0.2), 0.42), (2.3, 0.08, 0.2), 'grey_dk')
            for dx in (-0.85, 0.85):
                P.box((d * 3.1 + dx, s * (gauge / 2 + 0.22), 0.42), (0.26, 0.14, 0.28), 'iron_plain')
    P.finish()
    for d in (1, -1):
        both_sides(name + '_num%d' % (d + 1), number, root, d * 3.55, W / 2 - 0.01, 1.62, 0.36, mats('letter'))
    vk.update(fairlead_p=fl[1], fairlead_s=fl[-1], cabs=[[3.6, 0.0, 1.25], [-3.6, 0.0, 1.25]])
    _store(root, vk)
    return root


def mule_track(name='mule_track', length=60.0, loc=(0, 0, 0), yaw=0.0, gauge=1.524, slab=3.4, wear=0.4, rack=True, over=None):
    """the towing track on the lock wall, centred on the origin along x: two rails at `gauge`, the raised centre rack
    (a ladder rack: two bars and rungs), the conduit slot, in a concrete strip `slab` wide (0 = no concrete)"""
    mats = Mats(name, wear, over)
    root = _root(name, loc, yaw, 'mule_track', mats)
    P = Part(name + '_mesh', mats, root)
    h = length / 2
    if slab:
        P.bar((-h, -slab / 2, -0.5), (h, slab / 2, -0.09), 'concrete')
    for s in (1, -1):
        P.bar((-h, s * gauge / 2 - 0.035, -0.12), (h, s * gauge / 2 + 0.035, 0.0), 'steel')
        P.bar((-h, s * gauge / 2 - 0.08, -0.1), (h, s * gauge / 2 + 0.08, -0.07), 'iron2')
        if rack:
            P.bar((-h, s * 0.1 - 0.015, -0.09), (h, s * 0.1 + 0.015, 0.07), 'iron2')
    if rack:
        for i in range(int(length / 0.2)):
            P.box((-h + 0.1 + 0.2 * i, 0, 0.03), (0.07, 0.2, 0.05), 'steel')
    P.bar((-h, -gauge / 2 - 0.42, -0.095), (h, -gauge / 2 - 0.3, -0.08), 'dark')       # the power conduit slot
    P.finish()
    _store(root, dict(length=length, gauge=gauge))
    return root


def track(name='track', length=40.0, loc=(0, 0, 0), yaw=0.0, gauge=1.524, ties=True, ballast=True, wear=0.6, over=None):
    """a straight piece of construction track centred on the origin along x: rail tops at z 0"""
    mats = Mats(name, wear, over)
    root = _root(name, loc, yaw, 'track', mats)
    P = Part(name + '_mesh', mats, root)
    h = length / 2
    for s in (1, -1):
        P.bar((-h, s * gauge / 2 - 0.035, -0.13), (h, s * gauge / 2 + 0.035, 0.0), 'steel')
        P.bar((-h, s * gauge / 2 - 0.07, -0.15), (h, s * gauge / 2 + 0.07, -0.13), 'iron2')
    if ties:
        rp = random.Random(3)
        for i in range(int(length / 0.6)):
            P.box((-h + 0.3 + 0.6 * i, rp.uniform(-0.05, 0.05), -0.22), (0.22, gauge + 0.95, 0.15), 'tie', rot=(0, 0, rp.uniform(-0.03, 0.03)))
    if ballast:
        P.prism([(-gauge / 2 - 1.1, -0.34), (gauge / 2 + 1.1, -0.34), (gauge / 2 + 0.7, -0.2), (-gauge / 2 - 0.7, -0.2)], 'ballast', 'yz', -h, h)
    P.finish()
    _store(root, dict(length=length, gauge=gauge))
    return root


# ------------------------------------------------------------------ 9. Curtiss JN-3, 1916 (1st Aero Squadron)
SPECS['linen'] = dict(col='#e7dcb4', rough=0.7, spec=0.2, blot=0.05, facet=0.05, soot=0.08, plates=(40.0, 0.33, 0.012))
SPECS['propdisc'] = dict(col='#5a3a26', alpha=0.16, blot=0.0, facet=0.0)


def jn3(name='jn3', loc=(0, 0, 0), yaw=0.0, flying=False, number='43', star=True, crew=2, prop='blades', wear=0.4, over=None):
    """Curtiss JN-3 of the 1st Aero Squadron, Mexico 1916: unequal-span two-bay biplane (13.3 m upper, 10.4 m lower),
    8.3 m long, OX-5 with a nose radiator, king posts over the upper wing, clear-doped linen, grey-blue metal nose and
    struts (the plate), a red star on the rudder and 'S.C. No.' number. flying=False: on its wheels and tail skid with
    the root on the ground; flying=True: level, the root at the centre of gravity. vk['prop'] = the propeller object
    (spin(vk['prop'], rpm) keys it); prop = 'blades', 'disc' (a faint blur disc) or 'both'. vk['airframe'] = the empty
    to bank / pitch (rotation_euler x = roll, y = -pitch)."""
    mats = Mats(name, wear, over)
    root = _root(name, loc, yaw, 'jn3', mats)
    af = empty(name + '_airframe', (0, 0, 0), root)
    P = Part(name + '_body', mats, af)
    st = [(2.05, 0.27, 0.30, -0.40), (1.25, 0.36, 0.36, -0.50), (0.2, 0.40, 0.40, -0.54), (-1.4, 0.38, 0.38, -0.46), (-3.5, 0.22, 0.26, -0.24), (-5.75, 0.03, 0.14, -0.04)]
    rings = [[(x, -hw, zb), (x, hw, zb), (x, hw, zt), (x, -hw, zt)] for x, hw, zt, zb in st]
    P.loft(rings[:2], 'jn_metal', True, False)
    P.loft(rings[1:], 'linen', False, True)
    P.box((2.07, 0, -0.05), (0.06, 0.52, 0.66), 'jn_metal')                         # the radiator
    P.box((2.105, 0, -0.05), (0.02, 0.44, 0.56), 'dark')
    P.cyl((2.0, 0, 0.3), (2.0, 0, 0.42), 0.05, 'brass', n=6)
    for s in (1, -1):
        for i in range(4):
            P.box((1.38 + 0.17 * i, s * 0.16, 0.39), (0.12, 0.12, 0.22), 'iron_plain', rot=(-s * 0.45, 0, 0))    # the OX-5's cylinders
        P.cyl((1.3, s * 0.3, 0.3), (2.0, s * 0.3, 0.33), 0.04, 'iron2', n=6)        # exhaust
        for i in range(5):
            P.box((1.4 + 0.12 * i, s * 0.365, -0.1), (0.03, 0.02, 0.3), 'dark')     # louvres
    # the cockpits: dark wells, a padded rim, windscreens, the crew
    for k, (x0, x1) in enumerate(((0.0, 0.72), (-1.3, -0.55))):
        P.face([(x0, -0.27, 0.405), (x1, -0.27, 0.405), (x1, 0.27, 0.405), (x0, 0.27, 0.405)], 'dark')
        for y in (-0.29, 0.29):
            P.box(((x0 + x1) / 2, y, 0.41), (x1 - x0 + 0.08, 0.05, 0.05), 'mahog')
        for x in (x0, x1):
            P.box((x, 0, 0.41), (0.05, 0.6, 0.05), 'mahog')
        P.face([(x1 + 0.03, -0.22, 0.42), (x1 + 0.03, 0.22, 0.42), (x1 - 0.06, 0.18, 0.62), (x1 - 0.06, -0.18, 0.62)], 'glass')
        if crew > (1 - k):
            xc = (x0 + x1) / 2 - 0.08
            P.box((xc, 0, 0.36), (0.3, 0.46, 0.22), 'crew_khaki')
            P.cyl((xc, 0, 0.45), (xc, 0, 0.7), 0.105, 'crew_skin', n=6)
            P.cyl((xc - 0.02, 0, 0.56), (xc - 0.02, 0, 0.73), 0.12, 'mahog', n=6, r2=0.09)
    P.loft([[(-1.4, -0.2, 0.38), (-1.4, 0, 0.52), (-1.4, 0.2, 0.38)], [(-2.6, -0.05, 0.31), (-2.6, 0, 0.34), (-2.6, 0.05, 0.31)]], 'linen')    # the head fairing
    # ---- wings
    C = 1.5
    XU, ZU, XL, ZL = 0.95, 1.24, 0.62, -0.44

    def sec(xle, c, y, z):
        return [(xle, y, z), (xle - 0.28 * c, y, z + 0.078 * c), (xle - 0.72 * c, y, z + 0.045 * c), (xle - c, y, z + 0.004), (xle - 0.5 * c, y, z - 0.012 * c)]

    def wing(y0, y1, xle, z, dih):
        for s in (1, -1):
            zz = lambda y: z + dih * abs(y)
            P.loft([sec(xle, C, s * y0, zz(y0)), sec(xle, C, s * (y1 - 0.75), zz(y1 - 0.75)), sec(xle - 0.1, C * 0.9, s * (y1 - 0.2), zz(y1 - 0.2)),
                    sec(xle - 0.32, C * 0.62, s * y1, zz(y1))], 'linen')
    wing(0.0, 6.65, XU, ZU, 0.012)
    wing(0.38, 5.2, XL, ZL, 0.02)
    fr, rr = 0.2 * C, 0.68 * C
    up = lambda y, k: Vector((XU - k, y, ZU + 0.012 * abs(y) + 0.01))
    lo = lambda y, k: Vector((XL - k, y, ZL + 0.02 * abs(y) + 0.07))
    for s in (1, -1):
        for k in (fr, rr):
            # cabane struts from the fuselage to the centre section, the two interplane bays
            P.cyl((0.75 if k == fr else -0.1, s * 0.37, 0.37), up(s * 0.45, k), 0.028, 'jn_strut', n=6, oval=2.3)
            for y in (2.6, 4.8):
                P.cyl(lo(s * y, k), up(s * y, k), 0.03, 'jn_strut', n=6, oval=2.4)
            for ya, yb in ((0.42, 2.6), (2.6, 4.8)):                                # flying and landing wires
                rig(P, lo(s * ya, k), up(s * yb, k), 'wire', 0.02)
                rig(P, up(s * ya, k), lo(s * yb, k), 'wire', 0.02)
            # the king post over the outer strut and its wires to the overhang
            kp = up(s * 4.8, k) + Vector((0, 0, 0.6))
            P.cyl(up(s * 4.8, k) + Vector((0, 0, 0.08)), kp, 0.022, 'jn_strut', n=6, oval=2.0)
            rig(P, kp, up(s * 6.45, k) + Vector((0, 0, 0.09)), 'wire', 0.02)
            rig(P, kp, up(s * 3.0, k) + Vector((0, 0, 0.09)), 'wire', 0.02)
        for y in (2.6, 4.8):                                                        # incidence wires between the front and rear struts
            rig(P, lo(s * y, fr), up(s * y, rr), 'wire', 0.018)
            rig(P, up(s * y, fr), lo(s * y, rr), 'wire', 0.018)
        P.tube([(XL - 0.35, s * 4.8, ZL + 0.07), (XL - 0.55, s * 4.85, ZL - 0.22), (XL - 0.95, s * 4.8, ZL + 0.07)], 0.018, 'jn_strut', n=4)    # the wing-tip skid
        # the upper ailerons' hinge line and horn
        P.box((XU - 0.74 * C, s * 5.0, ZU + 0.012 * 5 + 0.062), (0.03, 3.0, 0.012), 'jn_strut')
    # ---- the tail: stabiliser and elevators, fin and rudder, the red star
    P.prism([(-4.5, 0.05), (-5.15, 1.45), (-5.7, 1.62), (-6.3, 1.5), (-6.35, 0.25), (-6.35, -0.25), (-6.3, -1.5), (-5.7, -1.62), (-5.15, -1.45), (-4.5, -0.05)], 'linen', 'xy', 0.1, 0.15)
    P.box((-5.62, 0, 0.152), (0.03, 3.1, 0.012), 'jn_strut')
    P.prism([(-4.85, 0.14), (-5.55, 0.72), (-5.72, 1.22), (-6.05, 1.5), (-6.42, 1.42), (-6.62, 1.02), (-6.6, 0.2), (-6.3, -0.12), (-5.8, 0.0)], 'linen', 'xz', -0.022, 0.022)
    P.box((-5.74, 0, 0.7), (0.03, 0.05, 1.3), 'jn_strut')
    if star:
        for s in (1, -1):
            pts = []
            for i in range(10):
                rr_ = 0.3 if i % 2 == 0 else 0.118
                a = PI / 2 + i * PI / 5
                pts.append((-6.17 + rr_ * math.cos(a), s * 0.027, 0.8 + rr_ * math.sin(a)))
            P.face(pts, 'fl_red')
    for s in (1, -1):
        rig(P, (-5.3, s * 1.3, 0.15), (-5.9, 0, 1.35), 'wire', 0.015)
        rig(P, (-5.3, s * 1.3, 0.1), (-5.0, s * 0.1, -0.15), 'wire', 0.015)
    # ---- the undercarriage, the tail skid
    AX, AZ, WR = 0.55, -1.42, 0.33
    for s in (1, -1):
        P.cyl((0.98, s * 0.36, -0.5), (AX, s * 0.8, AZ), 0.03, 'jn_strut', n=6, oval=2.2)
        P.cyl((0.1, s * 0.38, -0.54), (AX, s * 0.8, AZ), 0.03, 'jn_strut', n=6, oval=2.2)
        P.wheel((AX, s * 0.92, AZ), WR, 0.085, 'linen', key_tyre='rubber', n=16)
        rig(P, (0.98, s * 0.36, -0.5), (AX, -s * 0.8, AZ), 'wire', 0.015)
    P.cyl((AX, -1.0, AZ), (AX, 1.0, AZ), 0.03, 'steel', n=6)
    P.cyl((-5.15, 0, -0.16), (-5.7, 0, -0.62), 0.03, 'mahog', n=4)
    P.cyl((-5.4, 0, -0.05), (-5.45, 0, -0.4), 0.02, 'jn_strut', n=4)
    P.finish()
    both_sides(name + '_num', 'S.C. ' + number, af, -2.7, 0.325, 0.02, 0.26, mats('dark'))
    # ---- the propeller (its own object, spinning about x)
    Pp = Part(name + '_prop', mats, af, (2.2, 0, 0))
    Pp.cyl((-0.1, 0, 0), (0.12, 0, 0), 0.1, 'prop', n=8)
    Pp.cyl((0.12, 0, 0), (0.15, 0, 0), 0.06, 'steel', n=6)
    for q in (0, PI):
        with Pp.at((0, 0, 0), (q, 0, 0)):
            bl = []
            for r_, w, t, tw in ((0.08, 0.13, 0.08, 50), (0.55, 0.25, 0.04, 26), (1.05, 0.2, 0.022, 15), (1.27, 0.07, 0.012, 12)):
                c, s_ = math.cos(R(tw)), math.sin(R(tw))
                bl.append([(a * c - b * s_, a * s_ + b * c, r_) for a, b in ((-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2))])
            Pp.loft(bl, 'prop')
    pr = Pp.finish()
    Pd = Part(name + '_propdisc', mats, af, (2.2, 0, 0))
    Pd.disc((0.02, 0, 0), 1.28, (1, 0, 0), 'propdisc', n=20)
    pd = Pd.finish()
    pd.visible_shadow = False
    pd.hide_render = pd.hide_viewport = prop == 'blades'
    pr.hide_render = pr.hide_viewport = prop == 'disc'
    # ---- attitude
    a = math.atan2((-0.62) - (AZ - WR), AX - (-5.7))
    if flying:
        af.location, af.rotation_euler = (0, 0, 0), (0, 0, 0)
    else:
        af.rotation_euler = (0, -a, 0)
        af.location = (0, 0, -(AX * math.sin(a) + AZ * math.cos(a) - WR))
    _store(root, dict(airframe=af.name, prop=pr.name, prop_disc=pd.name, span=13.3, length=8.3, ground_pitch=math.degrees(a),
                      wheels=[[AX, 0.92, AZ], [AX, -0.92, AZ]]))
    return root


# ------------------------------------------------------------------ 10. Army trucks, 1916: Jeffery Quad / White
def army_truck(name='truck', loc=(0, 0, 0), yaw=0.0, make='jeffery', canvas=True, load=0.6, driver=True, number='U.S.A. 4107',
               wear=0.6, colour=None, seed=0, over=None):
    """A 1916 Army supply truck. make='jeffery': the Jeffery (Nash) Quad, four equal steel-spoked wheels on solid
    tyres, a tall flat radiator and short hood, an open cab under a canvas top; make='white': a White 1.5-ton, a longer
    hood with a rounded radiator, curved front mudguards, dual rear wheels. canvas=True covers the body with a tilt on
    bows; otherwise the bare bows and a load of crates (load 0..1). Origin: the ground, midway between the axles.
    roll(root, metres) turns the wheels."""
    o = dict(paint='olive')
    if colour:
        o['olive'] = {'col': colour}
    o.update(over or {})
    mats = Mats(name, wear, o)
    root = _root(name, loc, yaw, 'truck', mats)
    vk = dict(axles=[])
    J = make == 'jeffery'
    WB = 3.15 if J else 3.7
    XF, XR = WB / 2, -WB / 2
    RF, RRr = (0.46, 0.46) if J else (0.43, 0.47)
    TR = 0.76
    P = Part(name + '_body', mats, root)
    ZF = 0.68
    for s in (1, -1):
        P.bar((XR - 1.0, s * 0.4, ZF), (XF + 0.75, s * 0.46, ZF + 0.13), 'iron_plain')
        for x, r in ((XF, RF), (XR, RRr)):                                          # leaf springs
            P.box((x, s * 0.52, r + 0.12), (1.1, 0.07, 0.06), 'iron2')
            P.box((x, s * 0.52, r + 0.07), (0.8, 0.07, 0.05), 'iron2')
    for x, r in ((XF, RF), (XR, RRr)):
        P.cyl((x, 0, r), (x - 0.25, 0, r), 0.2, 'iron_plain', n=8)                   # the differential (the Quad drives both)
    P.cyl((XR, 0, RRr), (XF, 0, RF), 0.04, 'iron_plain', n=6)
    # ---- radiator, hood, lamps
    HL = 0.8 if J else 1.25
    XD = XF + (0.05 if J else -0.35)                                                # the dash
    XN = XD + HL                                                                    # the radiator face
    HWd, HZ = (0.4, 1.66) if J else (0.37, 1.5)
    if J:
        P.bar((XN, -0.42, ZF + 0.1), (XN + 0.13, 0.42, HZ + 0.1), 'paint')
        P.bar((XN + 0.13, -0.36, ZF + 0.2), (XN + 0.15, 0.36, HZ), 'dark')
        for i in range(7):
            P.box((XN + 0.155, -0.3 + 0.1 * i, (ZF + 0.2 + HZ) / 2), (0.012, 0.018, HZ - ZF - 0.24), 'iron2')
    else:
        outline = [(-0.4, ZF + 0.1), (0.4, ZF + 0.1), (0.4, HZ - 0.1), (0.28, HZ + 0.08), (0, HZ + 0.13), (-0.28, HZ + 0.08), (-0.4, HZ - 0.1)]
        P.prism(outline, 'paint', 'yz', XN, XN + 0.12)
        P.prism([(y * 0.84, (z - 1.1) * 0.84 + 1.1) for y, z in outline], 'dark', 'yz', XN + 0.12, XN + 0.135)
    P.cyl((XN + 0.06, 0, HZ + 0.1), (XN + 0.06, 0, HZ + 0.2), 0.045, 'brass', n=6)
    P.prism([(-HWd, ZF + 0.13), (HWd, ZF + 0.13), (HWd, HZ - 0.22), (HWd * 0.55, HZ), (-HWd * 0.55, HZ), (-HWd, HZ - 0.22)], 'paint', 'yz', XD, XN)
    for s in (1, -1):
        for i in range(int(HL / 0.11) - 1):
            P.box((XD + 0.12 + 0.11 * i, s * (HWd + 0.005), 1.12), (0.03, 0.02, 0.34), 'dark')
        P.box((XD + HL / 2, s * HWd * 0.55, HZ + 0.005), (HL, 0.03, 0.02), 'iron2')
        P.cyl((XN + 0.02, s * 0.56, 1.22), (XN + 0.2, s * 0.56, 1.22), 0.11, 'iron_plain', n=10, key_cap='glass')    # the head lamps
        P.cyl((XN + 0.2, s * 0.56, 1.22), (XN + 0.22, s * 0.56, 1.22), 0.12, 'brass', n=10, key_cap='glass')
        P.rod((XN + 0.08, s * 0.44, 1.2), (XN + 0.08, s * 0.56, 1.2), 0.03, 'iron_plain')
        # mudguards
        if J:
            P.box((XF, s * (TR + 0.02), RF + 0.56), (1.05, 0.3, 0.035), 'paint')
            P.box((XF - 0.62, s * (TR + 0.02), RF + 0.36), (0.035, 0.3, 0.44), 'paint', rot=(0, 0.5, 0))
        else:
            pts = [(XF + 0.62, RF + 0.1), (XF + 0.45, RF + 0.48), (XF, RF + 0.62), (XF - 0.5, RF + 0.5), (XF - 0.8, RF + 0.1), (XF - 1.0, ZF + 0.02), (XD - 0.9, ZF + 0.02)]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                P.face([(x0, s * (TR - 0.14), z0), (x1, s * (TR - 0.14), z1), (x1, s * (TR + 0.16), z1), (x0, s * (TR + 0.16), z0)], 'paint')
        P.box((XD - 0.55, s * (TR + 0.1), ZF - 0.12), (0.7, 0.26, 0.04), 'wood')     # the step
        P.rod((XD - 0.55, s * (TR - 0.05), ZF), (XD - 0.55, s * (TR + 0.1), ZF - 0.12), 0.035, 'iron_plain')
    # ---- the cab: dash, floor, bench seat, steering, the canvas top on four posts
    XS = XD - 1.0                                                                   # the seat back
    P.bar((XD - 0.04, -0.72, ZF + 0.13), (XD, 0.72, HZ + 0.02), 'paint')
    P.bar((XS - 0.05, -0.8, ZF + 0.1), (XD, 0.8, ZF + 0.16), 'wood')
    P.bar((XS, -0.78, ZF + 0.16), (XS + 0.5, 0.78, ZF + 0.6), 'paint')              # the seat box
    P.bar((XS + 0.02, -0.74, ZF + 0.6), (XS + 0.52, 0.74, ZF + 0.72), 'rubber')     # the cushion
    P.bar((XS - 0.06, -0.78, ZF + 0.6), (XS + 0.03, 0.78, ZF + 1.2), 'paint')       # the seat back
    for s in (1, -1):
        P.bar((XS, s * 0.78 - 0.02, ZF + 0.16), (XS + 0.55, s * 0.78 + 0.02, ZF + 0.95), 'paint')
    yd = -0.36 if J else 0.36                                                       # the Quad was right-hand drive
    P.cyl((XD - 0.02, yd, ZF + 0.55), (XD - 0.5, yd, ZF + 1.12), 0.025, 'iron_plain', n=6)
    with P.at((XD - 0.5, yd, ZF + 1.12), (0, -0.7, 0)):
        for i in range(10):
            a0, a1 = 2 * PI * i / 10, 2 * PI * (i + 1) / 10
            P.rod((0, 0.22 * math.cos(a0), 0.22 * math.sin(a0)), (0, 0.22 * math.cos(a1), 0.22 * math.sin(a1)), 0.035, 'mahog')
        for a0 in (0, PI / 2):
            P.rod((0, -0.22 * math.cos(a0), -0.22 * math.sin(a0)), (0, 0.22 * math.cos(a0), 0.22 * math.sin(a0)), 0.02, 'iron_plain')
    for y in (-0.05, 0.08):
        P.rod((XD - 0.45, y, ZF + 0.16), (XD - 0.4, y, ZF + 0.8), 0.025, 'iron_plain')      # brake and gear levers
    ZT = ZF + 1.78
    for s in (1, -1):
        P.rod((XD, s * 0.74, HZ), (XD + 0.12, s * 0.8, ZT), 0.045, 'paint')
        P.rod((XS - 0.03, s * 0.8, ZF + 1.2), (XS - 0.03, s * 0.8, ZT), 0.045, 'paint')
    top = arch_roof(P, XS - 0.12, XD + 0.42, 0.86, ZT, 0.1, 'canvas', t=0.035, ang=40.0, n=6)
    P.face([(XD + 0.42, -0.86, ZT - 0.03), (XD + 0.42, 0.86, ZT - 0.03), (XD + 0.44, 0.86, ZT - 0.22), (XD + 0.44, -0.86, ZT - 0.22)], 'canvas')   # the rolled storm curtain
    if driver:
        figure(P, (XS + 0.02, yd, ZF + 0.72 - 0.5), 1.72, top='crew_khaki', legs='crew_khaki', hat='crew_khaki', seated=True, arm=1.25)
    # ---- the body: plank sides on stakes, a tailgate, bows, the canvas tilt or a load
    BX0, BX1, BW, BZ = XR - 1.02, XS - 0.12, 0.93, max(RRr * 2 + 0.06, 0.98)
    P.bar((BX0, -BW, BZ - 0.08), (BX1, BW, BZ), 'wood')
    for y in (-0.55, 0.0, 0.55):
        P.bar((BX0, y - 0.04, ZF + 0.13), (BX1, y + 0.04, BZ - 0.08), 'wood')
    SHh = 0.6
    for s in (1, -1):
        P.bar((BX0, s * BW - 0.025, BZ), (BX1, s * BW + 0.025, BZ + SHh), 'paint_wood')
        for x in [BX0 + 0.12 + (BX1 - BX0 - 0.24) * i / 4 for i in range(5)]:
            P.bar((x - 0.035, s * (BW + 0.025), BZ - 0.1), (x + 0.035, s * (BW + 0.06), BZ + SHh + 0.02), 'paint')
    for x in (BX0, BX1):
        P.bar((x - 0.025, -BW, BZ), (x + 0.025, BW, BZ + (SHh if x == BX1 else SHh * 0.85)), 'paint_wood')
    for s in (1, -1):
        P.rod((BX0 - 0.03, s * (BW - 0.1), BZ + 0.45), (BX0 - 0.03, s * (BW - 0.3), BZ + 0.1), 0.02, 'iron2')
    hw, z0, rise = BW + 0.02, BZ + SHh + 0.42, 0.52
    if canvas:
        topc = arch_roof(P, BX0 - 0.03, BX1 + 0.03, hw, z0, rise, 'canvas', t=0.03, ang=75.0, n=8)
        for s in (1, -1):
            P.face([(BX0 - 0.03, s * hw, z0), (BX1 + 0.03, s * hw, z0), (BX1 + 0.03, s * (hw + 0.015), BZ + SHh - 0.12), (BX0 - 0.03, s * (hw + 0.015), BZ + SHh - 0.12)], 'canvas')
        P.prism(topc + [(hw, BZ + SHh), (-hw, BZ + SHh)], 'canvas', 'yz', BX1 - 0.01, BX1 + 0.02)      # the closed front
        P.prism([(y * 0.9, BZ + SHh + (z - BZ - SHh) * 0.9) for y, z in topc] + [(hw * 0.9, BZ + SHh), (-hw * 0.9, BZ + SHh)], 'dark', 'yz', BX0 + 0.25, BX0 + 0.27)   # the open back
        for i in range(4):                                                          # the bows show as ridges, the lashings as dots
            x = BX0 + 0.1 + (BX1 - BX0 - 0.2) * i / 3
            arch_roof(P, x - 0.025, x + 0.025, hw + 0.012, z0, rise + 0.012, 'canvas', t=0.02, ang=75.0, n=8)
            for s in (1, -1):
                P.rod((x, s * (hw + 0.02), z0), (x, s * (BW + 0.06), BZ + SHh - 0.2), 0.018, 'rope')
    else:
        for i in range(4):
            x = BX0 + 0.1 + (BX1 - BX0 - 0.2) * i / 3
            arch_roof(P, x - 0.02, x + 0.02, hw, z0, rise, 'wood_lt', t=0.035, ang=75.0, n=8)
            for s in (1, -1):
                P.rod((x, s * hw, z0), (x, s * hw, BZ + SHh - 0.05), 0.04, 'wood_lt')
        rp = random.Random(seed + 11)
        n = int(round(load * 12))
        for i in range(n):
            lx, ly = i % 4, (i // 4) % 3
            sz = (rp.uniform(0.45, 0.6), rp.uniform(0.42, 0.55), rp.uniform(0.32, 0.45))
            P.box((BX0 + 0.4 + lx * (BX1 - BX0 - 0.7) / 3, -0.55 + ly * 0.55, BZ + sz[2] / 2 + (0.42 if i >= 12 else 0)), sz, 'wood_lt' if rp.random() < 0.7 else 'canvas',
                  rot=(0, 0, rp.uniform(-0.12, 0.12)))
    P.finish()
    both_sides(name + '_num', number, root, (BX0 + BX1) / 2, BW + 0.032, BZ + SHh * 0.5, 0.17, mats('letter'))
    # ---- wheels: steel-spoked on solid tyres
    for nm, x, r, dual in (('front', XF, RF, False), ('rear', XR, RRr, not J)):
        A = Part('%s_%s_ax' % (name, nm), mats, root, (x, 0, r))
        for s in (1, -1):
            for k in range(2 if dual else 1):
                A.wheel((0, s * (TR - k * 0.17), 0), r, 0.13, 'paint', key_hub='paint', spokes=8 if J else 12, key_tyre='rubber', tyre=0.075, n=16, boss=0.14)
        A.cyl((0, -TR, 0), (0, TR, 0), 0.06, 'iron_plain', n=6)
        vk['axles'].append([A.finish().name, r])
    vk.update(length=BX1 - BX0 + 2.6, seat=[XS + 0.25, yd, ZF + 0.72], body=[(BX0 + BX1) / 2, 0.0, BZ], lamps=[[XN + 0.22, 0.56, 1.22], [XN + 0.22, -0.56, 1.22]])
    _store(root, vk)
    return root


SPECS['paint_wood'] = dict(col='#5a583c', planks=(0.15, 3.0), grain=0.1, rust=0.0, chips=0.35, chip_col='#8d7a58', soot=0.3, blot=0.1)


# ================================================================== the turntable (this file's own test; see the header)
TT = {
    'connecticut': (lambda: connecticut('connecticut', jack=True), 'water', (30, 5, 11), (40, 36, 8)),
    'oregon': (lambda: oregon('oregon'), 'water', (15, 4, 8), (30, 28, 6)),
    'nashville': (lambda: nashville('nashville', beam=18.0), 'water', (15, 1, 6.5), (17, 16, 4)),
    'ancon': (lambda: ancon('ancon'), 'water', (14, 4, 14), (36, 32, 5)),
    'panamax': (lambda: panamax('panamax'), 'water', (-100, 8, 24), (62, 64, 12)),
    'launch': (lambda: launch('launch'), 'water', (-0.5, 0, 1.4), (6.5, 6.5, 2.2)),
    'loco': (lambda: locomotive('loco', crew=2), 'rail', (2.0, 1.0, 1.7), (5.2, 5.6, 0.9)),
    'dirt_car': (lambda: dirt_car('car', side=-1), 'rail', (2.6, 0.5, 1.5), (5.0, 6.0, 2.4)),
    'shovel': (lambda: steam_shovel('shovel', swing=-28, stick=48, crowd=0.75, fill=0.8, crew=2), 'rail', (8.2, -2.0, 3.6), (7.0, 9.0, 1.0)),
    'mule': (lambda: mule('mule', crew=1), 'mule', (2.6, 1.0, 1.9), (5.2, 5.4, 1.2)),
    'jn3': (lambda: jn3('jn3'), 'land', (1.3, 0.6, 1.6), (4.6, 4.6, 0.6)),
    'truck': (lambda: army_truck('truck'), 'land', (1.3, 0.7, 1.35), (3.6, 3.8, 0.5)),
    'truck_white': (lambda: army_truck('truckw', make='white', canvas=False), 'land', (1.3, 0.7, 1.35), (3.8, 4.0, 0.6)),
    'fleet': (lambda: _tt_fleet(), 'water', (-300, 0, 12), (260, 240, 60)),
}


def _tt_fleet():
    a = connecticut('bb0', detail=0)
    for i in range(1, 4):
        instance(a, 'bb%d' % i, loc=(-400.0 * i, 0, 0))
    return a


def _turntable():
    import time
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = os.path.abspath(argv[0] if argv else 'tests/ep4_preview/vehicles')
    scale = int(argv[1]) if len(argv) > 1 else 50
    os.makedirs(out, exist_ok=True)
    want = os.environ.get('VK_MODELS', 'all')
    names = list(TT) if want == 'all' else [n for n in want.split(',') if n in TT]
    views = os.environ.get('VK_VIEWS', '34,side,detail,sil').split(',')
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = int(os.environ.get('SAMPLES', '16'))
    ee.use_gtao, ee.gtao_distance, ee.gtao_factor = True, 2.0, 1.1
    ee.use_soft_shadows = True
    ee.shadow_cascade_size = '2048'
    ee.use_shadow_high_bitdepth = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, scale
    sc.render.image_settings.file_format = 'PNG'
    lv = bpy.app.driver_namespace.get('look_v2')
    if lv and os.environ.get('LOOK_V2'):
        try:
            lv['enable'](['grade', 'key'], mood='day')
        except Exception as e:
            print('VK look_v2 enable failed', e, flush=True)
    black = glow('vk_tt_black', '#000000', 0.0)
    for nm in names:
        t0 = time.time()
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
            for d in list(coll):
                if d.users == 0 and d.name != 'vk_tt_black':
                    coll.remove(d)
        fn, ground, tgt, off = TT[nm]
        root = fn()
        bpy.context.view_layer.update()
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for ob in root.children_recursive:
            if ob.type != 'MESH' or 'smoke' in ob.name or 'flag' in ob.name:
                continue
            for c in ob.bound_box:
                w = ob.matrix_world @ Vector(c)
                lo = Vector((min(lo.x, w.x), min(lo.y, w.y), min(lo.z, w.z)))
                hi = Vector((max(hi.x, w.x), max(hi.y, w.y), max(hi.z, w.z)))
        if ground == 'water':
            lo.z = 0.0
        if nm == 'fleet':
            lo.x = -1300.0
        cen, size = (lo + hi) / 2, hi - lo
        mats = Mats('tt', 0.3, {'ground': {'col': '#c7b08a', 'blot': 0.1, 'facet': 0.03}, 'land': 'ground'})
        SPECS.setdefault('ground', dict(col='#c7b08a', blot=0.1, facet=0.03, rough=0.95))
        G = Part('tt_ground', mats, None)
        gz = {'water': 0.0, 'rail': -0.34, 'mule': -0.09, 'land': 0.0}[ground]
        gs = max(size.x, size.y) * 6 + 40
        G.face([(cen.x - gs, cen.y - gs, gz), (cen.x + gs, cen.y - gs, gz), (cen.x + gs, cen.y + gs, gz), (cen.x - gs, cen.y + gs, gz)], 'water' if ground == 'water' else ('concrete' if ground == 'mule' else 'ground'))
        gob = G.finish()
        extra = [gob]
        if ground == 'rail':
            extra.append(track('tt_track', size.x + 14, (cen.x, 0, 0)))
        if ground == 'mule':
            extra.append(mule_track('tt_track', size.x + 14, (cen.x, 0, 0), slab=0))
        sun = _link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
        sun.data.energy, sun.data.angle, sun.data.color = 3.4, R(1.5), (1.0, 0.96, 0.9)
        sun.data.shadow_cascade_max_distance = max(60.0, size.length * 3)
        sun.rotation_euler = (Vector((-0.55, -0.62, -0.56))).to_track_quat('-Z', 'Y').to_euler()
        if not sc.world:
            sc.world = bpy.data.worlds.new('vk_tt')
        sc.world.use_nodes = True
        bg = sc.world.node_tree.nodes['Background']
        bg.inputs['Color'].default_value = srgb('#aebfca') + (1,)
        bg.inputs['Strength'].default_value = 0.9
        cam = _link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
        sc.camera = cam
        cam.data.clip_start, cam.data.clip_end = 0.1, 20000.0
        face_camera(cam)
        asp = 16 / 9

        def aim(pos, tg, lens):
            cam.data.lens = lens
            cam.location = pos
            cam.rotation_euler = (Vector(tg) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
            sc.frame_set(sc.frame_current)                  # the soft cards' Track-To must follow the moved camera
            bpy.context.view_layer.update()

        for v in views:
            sc.render.film_transparent = False
            sc.view_layers[0].material_override = None
            for e_ in extra:
                for o_ in [e_] + list(e_.children_recursive):
                    o_.hide_render = False
            sc.render.resolution_percentage = scale
            for o_ in bpy.data.objects:
                if o_.get('vk_card'):
                    o_.hide_render = (v == 'sil')
            if v == '34':
                lens = 50.0
                rad = size.length / 2
                dist = rad / math.tan(math.atan(18.0 / lens)) * 0.86
                d = Vector((0.74, 0.60, 0.26)).normalized()
                aim(cen + d * dist + Vector((0, 0, size.z * 0.05)), cen, lens)
            elif v in ('side', 'sil'):
                lens = 85.0
                hf = math.atan(18.0 / lens)
                dist = max(size.x / 2 / math.tan(hf), size.z / 2 / math.tan(math.atan(18.0 / asp / lens))) * 1.12
                aim(cen + Vector((0, dist, 0)), cen, lens)
                if v == 'sil':
                    sc.view_layers[0].material_override = black
                    for e_ in extra:
                        for o_ in [e_] + list(e_.children_recursive):
                            o_.hide_render = True
                    sc.render.film_transparent = True
                    sc.render.resolution_percentage = 25
            else:
                if nm == 'fleet':
                    continue
                aim(Vector(tgt) + Vector(off), tgt, 50.0)
            sc.render.filepath = os.path.join(out, '%s_%s.png' % (nm, v))
            bpy.ops.render.render(write_still=True)
        print('VK turntable', nm, 'objects', len(bpy.data.objects), 'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'),
              round(time.time() - t0, 1), 's', flush=True)


if os.environ.get('VK_TURNTABLE') and __name__ in ('__main__', 'vehicles_kit_tt'):
    _turntable()
