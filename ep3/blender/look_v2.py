# Look v2 (Ep 3 look-dev, Dec 1 2026): opt-in switches on top of the series look. Nothing here changes a scene unless
# the scene (or the command line) asks for it. Audit and reasons: ep3/LOOKDEV_AUDIT.md in the style repo; log in
# ep3/blender/NOTES_lookdev.md.
#
# Use (load BEFORE render/cards_hook.py, so this wrapper sits inside the hook's and runs after the cards are swapped in):
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py --python ep3/blender/<scene>.py -- ...
# Environment:
#   LOOK_V2=cardlight,levels,contact,grade   the switches to turn on ('all' = ALL_DEFAULT below); unset = off, the render
#                                            is exactly what it was
#   LOOK_V2_MOOD=day|interior|night          override the mood (else guessed from the sun and the ambient light)
#   LOOK_V2_PARAMS='{"thr_a": 0.4}'          override any PARAMS value (JSON)
#   LOOK_V2_AB=1 | base,grade,all            A/B stills: every render call writes <name>__<variant>.png for the untouched
#                                            base, each switch alone and all together (or just the variants listed)
#   LOOK_V2_TIME=1                           with LOOK_V2_AB: render each variant a second time and print its time
# A scene can also opt in from its own code (after the module is loaded as above):
#   bpy.app.driver_namespace['look_v2']['enable'](['cardlight', 'levels', 'contact', 'grade'], mood='day', thr_a=0.9)
#
# The switches
#   cardlight  the card material takes the scene's light instead of the flat 0.45 emission + camera-facing Lambert:
#              the light reaching the card (cast shadows included) is read with a normal turned to the key light, and
#              mapped to TWO poster tones: a lit tone carrying the light's hue, a shade tone carrying the ambient
#              colour. A card in sun never blows out, a card in the house's shadow sits in it, a card by a lantern is
#              warm on a blue night. Replaces the per-scene EMIT / SHADE card hacks.
#   levels     the sprites' range is fitted to the sets': white -> paper cream, black -> ink (no pure white or black)
#   rim        a thin paper-cut highlight on the card's edge that faces the key light (off in shade)
#   contact    a soft dark ellipse on the ground under every card (grounding where there is no sun shadow)
#   fgdark     cards nearer than the focus drop into the shade tone (the plates' dark foreground row)
#   key        bolder poster light: a crisper, warmer sun and a saturated blue-violet shadow colour (night: deeper blue)
#   grade      the print: an S-curve in display space between an ink black and a paper white, cool shadows / warm
#              lights, a little saturation
#   paper      a static paper tooth and a slight vignette
import bpy, colorsys, json, math, os, time
from mathutils import Vector

SWITCHES = ('cardlight', 'levels', 'rim', 'contact', 'fgdark', 'key', 'grade', 'paper')
ALL_DEFAULT = ('cardlight', 'levels', 'rim', 'contact', 'grade')             # what 'all' means: the adopted set (see the audit's verdicts;
#                                                                             'key', 'fgdark' and 'paper' are per-shot choices, not defaults)
CARD_SWITCHES = {'cardlight', 'levels', 'rim', 'fgdark', 'contact'}

PARAMS = {
    # ---- cardlight: thresholds on the light reaching the card (white diffuse, linear). None = from the mood:
    #      day: thr_a / thr_b = 0.14 / 0.32 x the sun's full value; interior and night: the values below
    'thr_a': None, 'thr_b': None,
    'thr_interior': (0.15, 0.9), 'thr_night': (0.02, 0.35),
    'shade_value': {'day': 0.68, 'interior': 0.55, 'night': 0.13},   # the shade tone = ambient hue x this
    'shade_sat': {'day': 0.9, 'interior': 0.5, 'night': 0.7},        # how much of the ambient hue the shade tone keeps
    'hue_amt': {'day': 0.35, 'interior': 0.35, 'night': 0.8},         # how much of the light's hue the lit tone keeps
    'lit_gain': {'day': 1.12, 'interior': 1.0, 'night': 1.0},
    'side_lo': {'day': -0.3, 'interior': -0.9, 'night': -0.95},      # key this far behind the card: the side we see is in shade
    'w_up': {'day': 0.0, 'interior': 0.45, 'night': 0.3},             # share of the light read with an upward normal
    # ---- levels (sRGB): black -> ink, white -> cream
    'ink': (0.06, 0.06, 0.082), 'cream': (0.955, 0.925, 0.845),
    # ---- rim
    'rim_width': 0.008, 'rim_aspect': 2.2, 'rim_strength': {'day': 0.35, 'interior': 0.6, 'night': 0.6}, 'rim_mix': 0.35, 'rim_col': (1.0, 0.96, 0.84),
    # ---- contact
    'contact_strength': {'day': 0.42, 'interior': 0.5, 'night': 0.55}, 'contact_min_h': 0.6,
    'contact_col': {'day': (0.05, 0.055, 0.09), 'interior': (0.03, 0.028, 0.03), 'night': (0.0, 0.002, 0.008)},
    # ---- fgdark: cards nearer than fg0 x focus distance are fully in shade, back to normal by fg1 x focus
    'fg0': 0.45, 'fg1': 0.8, 'fg_strength': 0.7,
    # ---- key
    'sun_angle': 0.7, 'sun_sat': 1.3, 'amb_hue': {'day': 0.605, 'night': 0.62}, 'amb_sat': {'day': 0.27, 'night': 0.6},
    # ---- grade (display space)
    'grade_lo': (0.06, 0.064, 0.092), 'grade_hi': (0.985, 0.957, 0.88),
    'grade_lo_k': {'day': 1.0, 'interior': 1.0, 'night': 0.45},
    'grade_s': {'day': 0.22, 'interior': 0.2, 'night': 0.1}, 'grade_sat': 1.07,
    # ---- paper
    'tooth': 0.05, 'mottle': 0.03, 'vignette': 0.14,
}

_S = dict(setup=False, mood=None, enabled=None, orig={}, blobs=[], g={}, comp={}, params=dict(PARAMS), api_on=None, api_mood=None)
_real_ops = bpy.ops


def _p(k):
    v = _S['params'][k]
    return v[_S['mood']] if isinstance(v, dict) else v


def _lin(c):
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c[:3])


def _lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


# ------------------------------------------------------------------------------------------------ the scene
def _amb_node(sc):
    try:
        w = sc.world.node_tree
        mixw = [n for n in w.nodes if n.type == 'MIX_SHADER'][0]
        return mixw.inputs[1].links[0].from_node
    except Exception:
        return None


def _ambient(sc):
    n = _amb_node(sc)
    if n is None or n.inputs['Color'].is_linked:
        return (0.5, 0.5, 0.5), 0.5
    return tuple(n.inputs['Color'].default_value)[:3], n.inputs['Strength'].default_value


def _sun():
    ob = bpy.data.objects.get('sun')
    return ob if (ob and ob.type == 'LIGHT' and ob.data.type == 'SUN') else None


def _guess_mood(sc):
    m = _S['api_mood'] or os.environ.get('LOOK_V2_MOOD')
    if m:
        return m
    col, st = _ambient(sc)
    amb = _lum(col) * st
    sun = _sun()
    e = sun.data.energy * _lum(sun.data.color) if sun and not sun.hide_render else 0.0
    if amb < 0.06 and e < 1.0:
        return 'night'
    return 'day' if e > 0.5 else 'interior'


def _key_light(sc):
    """(vector, is_point, colour): the sun's direction, or the position of the strongest lamp this frame"""
    sun = _sun()
    if _S['mood'] == 'day' and sun:
        d = sun.matrix_world.to_3x3() @ Vector((0, 0, 1))          # toward the sun
        return d.normalized(), 0.0, tuple(sun.data.color)
    best = None
    cam = sc.camera.matrix_world.translation if sc.camera else Vector((0, 0, 0))
    for ob in sc.objects:
        if ob.type != 'LIGHT' or ob.hide_render or ob.data.type == 'SUN' or ob.data.energy <= 0:
            continue
        p = ob.matrix_world.translation
        score = ob.data.energy / max(4.0, (p - cam).length_squared)
        if best is None or score > best[0]:
            best = (score, p.copy(), tuple(ob.data.color))
    if best is None:
        if sun:
            return (sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(), 0.0, tuple(sun.data.color)
        return Vector((0.3, -0.3, 0.9)).normalized(), 0.0, (1, 1, 1)
    return best[1], 1.0, best[2]


# ------------------------------------------------------------------------------------------------ shared values
_GDEF = (('on_light', 'F', 0.0), ('on_levels', 'F', 0.0), ('on_fg', 'F', 0.0), ('on_rim', 'F', 0.0),
         ('thr_a', 'F', 0.9), ('thr_b', 'F', 1.6), ('w_up', 'F', 0.0), ('hue_amt', 'F', 0.35), ('lit_gain', 'F', 1.0),
         ('key_is_point', 'F', 0.0), ('side_lo', 'F', -0.3), ('side_hi', 'F', 0.0), ('fg_d0', 'F', 1.0), ('fg_d1', 'F', 2.0), ('rim_mix', 'F', 0.7),
         ('shade_tint', 'C', (0.5, 0.55, 0.7)), ('rim_col', 'C', (1, 0.96, 0.84)),
         ('lev_scale', 'C', (1, 1, 1)), ('lev_off', 'C', (0, 0, 0)),
         ('key_vec', 'V', (0, 0, 1)), ('rim_w', 'V', (0.005, 0.012, 0)))


def _globals():
    ng = bpy.data.node_groups.get('lv2_globals')
    if ng is None:
        ng = bpy.data.node_groups.new('lv2_globals', 'ShaderNodeTree')
        go = ng.nodes.new('NodeGroupOutput')
        for name, kind, val in _GDEF:
            ng.interface.new_socket(name, in_out='OUTPUT', socket_type={'F': 'NodeSocketFloat', 'C': 'NodeSocketColor', 'V': 'NodeSocketVector'}[kind])
            n = ng.nodes.new({'F': 'ShaderNodeValue', 'C': 'ShaderNodeRGB', 'V': 'ShaderNodeCombineXYZ'}[kind])
            n.name = name
            ng.links.new(n.outputs[0], go.inputs[name])
            _S['g'][name] = (n, kind)
            _gset(name, val)
    return ng


def _gset(name, val):
    n, kind = _S['g'][name]
    if kind == 'F':
        n.outputs[0].default_value = float(val)
    elif kind == 'C':
        n.outputs[0].default_value = tuple(val)[:3] + (1.0,)
    else:
        for i in range(3):
            n.inputs[i].default_value = val[i]


# ------------------------------------------------------------------------------------------------ the card material
def _card_install(m):
    """add the v2 nodes to a card material built by cards_hook._card_material (or a scene's copy of it). With every
    switch at 0 the card is the old one read back through Shader to RGB."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    if 'lv2_g' in N:
        return False
    spr, b = N.get('sprite'), N.get('Principled BSDF')
    out = next((n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if not (spr and b and out and out.inputs['Surface'].links and b.inputs['Base Color'].links):
        return False
    fin = out.inputs['Surface'].links[0].from_node
    if fin.type != 'MIX_SHADER' or not fin.inputs[2].links or not fin.inputs['Fac'].links:
        return False
    body_old = fin.inputs[2].links[0].from_socket
    a_src = fin.inputs['Fac'].links[0].from_socket
    cs = b.inputs['Base Color'].links[0].from_socket
    while cs.node.name.startswith('shade') and cs.node.inputs[1].links:     # (ch67's night multiply, if it got in first)
        cs = cs.node.inputs[1].links[0].from_socket
    k = [0]

    def new(kind, **kw):
        n = N.new(kind)
        k[0] += 1
        n.name = f'lv2_{k[0]:02d}'
        for a, v in kw.items():
            setattr(n, a, v)
        return n

    def put(n, **ins):
        for key, v in ins.items():
            i = n.inputs[int(key[1:])] if key[0] == '_' and key[1:].isdigit() else n.inputs[key]
            if hasattr(v, 'is_output'):
                L.new(v, i)
            else:
                i.default_value = v
        return n

    def mix(kind, fac, a, c):
        return put(new('ShaderNodeMixRGB', blend_type=kind), Fac=fac, Color1=a, Color2=c).outputs[0]

    def math_(op, a, c=None, clamp=False):
        n = new('ShaderNodeMath', operation=op, use_clamp=clamp)
        put(n, _0=a)
        if c is not None:
            put(n, _1=c)
        return n.outputs[0]

    def vmath(op, a, c=None, d=None):
        n = new('ShaderNodeVectorMath', operation=op)
        put(n, _0=a)
        if c is not None:
            if op == 'SCALE':
                put(n, Scale=c)
            else:
                put(n, _1=c)
        if d is not None:
            put(n, _2=d)
        return n.outputs['Vector']

    def maprange(v, a, b_, lo, hi, kind='LINEAR'):
        n = new('ShaderNodeMapRange', interpolation_type=kind)
        n.clamp = True
        put(n, _0=v, _1=a, _2=b_, _3=lo, _4=hi)
        return n.outputs[0]

    g = N.new('ShaderNodeGroup')
    g.node_tree, g.name = _globals(), 'lv2_g'
    G = g.outputs
    white = (1.0, 1.0, 1.0, 1.0)
    # levels: the old shaders and the new one all read the fitted colour
    lev = vmath('MULTIPLY_ADD', cs, G['lev_scale'], G['lev_off'])
    col = mix('MIX', G['on_levels'], cs, lev)
    for l in list(cs.links):
        if not l.to_node.name.startswith('lv2_'):
            L.new(col, l.to_socket)
    # the light that reaches the card, read toward the key light (and a share from straight up)
    geo = new('ShaderNodeNewGeometry')
    kdir = vmath('NORMALIZE', vmath('SUBTRACT', G['key_vec'], vmath('SCALE', geo.outputs['Position'], G['key_is_point'])))
    d1 = put(new('ShaderNodeBsdfDiffuse'), Color=white, Normal=kdir)
    t1 = put(new('ShaderNodeShaderToRGB'), _0=d1.outputs[0]).outputs[0]
    upv = put(new('ShaderNodeCombineXYZ'), _0=0.0, _1=0.0, _2=1.0).outputs[0]      # (an unlinked Normal is the face's own)
    d2 = put(new('ShaderNodeBsdfDiffuse'), Color=white, Normal=upv)
    t2 = put(new('ShaderNodeShaderToRGB'), _0=d2.outputs[0]).outputs[0]
    T = mix('MIX', G['w_up'], t1, t2)
    lum = put(new('ShaderNodeRGBToBW'), _0=T).outputs[0]
    vis = maprange(lum, G['thr_a'], G['thr_b'], 0.0, 1.0, 'SMOOTHSTEP')
    # the side we see is lit only if the key is on the lens's side of the card: a backlit figure is in shade (with a rim)
    side = put(new('ShaderNodeVectorMath', operation='DOT_PRODUCT'), _0=geo.outputs['Incoming'], _1=kdir).outputs['Value']
    fac = math_('MULTIPLY', vis, maprange(side, G['side_lo'], G['side_hi'], 0.0, 1.0, 'SMOOTHSTEP'))
    sep = put(new('ShaderNodeSeparateColor'), _0=T)
    mx = math_('MAXIMUM', math_('MAXIMUM', math_('MAXIMUM', sep.outputs[0], sep.outputs[1]), sep.outputs[2]), 1e-4)
    hue = vmath('SCALE', T, math_('DIVIDE', 1.0, mx))
    lit0 = mix('MIX', G['hue_amt'], white, hue)
    lit = vmath('SCALE', lit0, G['lit_gain'])
    tint = mix('MIX', fac, G['shade_tint'], lit)
    newc = mix('MULTIPLY', 1.0, col, tint)
    oldc = put(new('ShaderNodeShaderToRGB'), _0=body_old).outputs[0]
    sel = mix('MIX', G['on_light'], oldc, newc)
    # the foreground row drops into the shade tone
    cam = new('ShaderNodeCameraData')
    fgm = maprange(cam.outputs['View Z Depth'], G['fg_d0'], G['fg_d1'], 1.0, 0.0, 'SMOOTHSTEP')
    fgc = mix('MULTIPLY', 1.0, col, G['shade_tint'])
    c2 = mix('MIX', math_('MULTIPLY', fgm, G['on_fg']), sel, fgc)
    # the rim: where a step toward the light leaves the silhouette
    tc = new('ShaderNodeTexCoord')
    vt = new('ShaderNodeVectorTransform', vector_type='VECTOR', convert_from='WORLD', convert_to='OBJECT')
    put(vt, _0=kdir)
    sx = put(new('ShaderNodeSeparateXYZ'), _0=vt.outputs[0])
    d2d = vmath('NORMALIZE', put(new('ShaderNodeCombineXYZ'), _0=sx.outputs[0], _1=sx.outputs[2], _2=0.0).outputs[0])
    uv2 = vmath('ADD', tc.outputs['UV'], vmath('MULTIPLY', d2d, G['rim_w']))
    rt = N.new('ShaderNodeTexImage')
    rt.name, rt.image, rt.extension, rt.interpolation = 'lv2_rim_tex', spr.image, 'CLIP', 'Cubic'
    L.new(uv2, rt.inputs['Vector'])
    rm = maprange(math_('SUBTRACT', a_src, rt.outputs['Alpha']), 0.25, 0.6, 0.0, 1.0)
    rs = math_('MULTIPLY', math_('MULTIPLY', rm, maprange(vis, 0.0, 1.0, 0.1, 1.0)), G['on_rim'])
    rimc = mix('MIX', G['rim_mix'], c2, mix('MULTIPLY', 1.0, G['rim_col'], lit0))
    c3 = mix('MIX', rs, c2, rimc)
    # out: an emission-only Principled (not an Emission node: the scenes' card-dimming handlers set every Emission's strength)
    pe = new('ShaderNodeBsdfPrincipled')
    put(pe, **{'Base Color': (0, 0, 0, 1), 'Roughness': 1.0, 'Emission Strength': 1.0})
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in pe.inputs:
            pe.inputs[nm].default_value = 0.0
    L.new(c3, pe.inputs['Emission Color'])
    L.new(pe.outputs[0], fin.inputs[2])
    return True


def _cards(sc):
    """(object, material) for every card in the scene: a quad whose material has a 'sprite' image node"""
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.materials or len(ob.data.vertices) != 4:
            continue
        m = ob.data.materials[0]
        if m and m.use_nodes and 'sprite' in m.node_tree.nodes:
            yield ob, m


# ------------------------------------------------------------------------------------------------ contact shadows
def _blob_material():
    m = bpy.data.materials.get('lv2_contact')
    if m:
        return m
    m = bpy.data.materials.new('lv2_contact')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL':
            N.remove(n)
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    tc = N.new('ShaderNodeTexCoord')
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    L.new(tc.outputs['UV'], sub.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    L.new(sub.outputs[0], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0.08, 0.5, 1.0, 0.0
    L.new(ln.outputs['Value'], mr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.name = 'strength'; st.inputs[1].default_value = 0.45
    L.new(mr.outputs[0], st.inputs[0])
    em = N.new('ShaderNodeEmission'); em.name = 'col'
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(st.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    m.show_transparent_back = False
    return m


def _blob_mesh():
    me = bpy.data.meshes.get('lv2_contact')
    if me is None:
        me = bpy.data.meshes.new('lv2_contact')
        me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='uv')
        for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = co
        me.materials.append(_blob_material())
    return me


def _blobs_sync(sc, on):
    have = {c.name for c, _ in _S['blobs']}
    if on:
        for card, _m in _cards(sc):
            if card.name not in have:
                bl = bpy.data.objects.new('lv2_contact_' + card.name, _blob_mesh())
                sc.collection.objects.link(bl)
                bl.visible_shadow = False
                _S['blobs'].append((card, bl))
    for card, bl in _S['blobs']:
        vs = card.data.vertices
        w, h = abs(vs[1].co.x - vs[0].co.x) * abs(card.scale.x), abs(vs[3].co.z - vs[0].co.z) * abs(card.scale.z)
        show = on and not card.hide_render and h >= _p('contact_min_h')
        bl.hide_render = not show
        if show:
            mw = card.matrix_world
            bl.location = mw.translation + Vector((0, 0, 0.015))
            bl.rotation_euler = (0, 0, card.rotation_euler[2])
            ww = min(1.3, max(0.34, w * 0.95))
            bl.scale = (ww, ww * 0.5, 1)


# ------------------------------------------------------------------------------------------------ the compositor
def _curve_pts(ch):
    lo, hi, s = _S['params']['grade_lo'][ch] * _p('grade_lo_k'), _S['params']['grade_hi'][ch], _p('grade_s')
    pts = []
    for d in (0.0, 0.03, 0.06, 0.1, 0.15, 0.21, 0.28, 0.36, 0.45, 0.55, 0.65, 0.75, 0.84, 0.92, 1.0):
        y = lo + (hi - lo) * (d - s * math.sin(2 * math.pi * d) / (2 * math.pi))
        pts.append((_lin((d,))[0], _lin((y,))[0]))
    return pts


def _comp_install(sc):
    ct = sc.node_tree
    if ct is None or 'lv2_curve' in ct.nodes:
        return
    comp = next((n for n in ct.nodes if n.type == 'COMPOSITE'), None)
    if comp is None or not comp.inputs['Image'].links:
        return
    src = comp.inputs['Image'].links[0].from_socket
    N, L = ct.nodes, ct.links
    cv = N.new('CompositorNodeCurveRGB')
    cv.name = 'lv2_curve'
    cv.mapping.extend = 'HORIZONTAL'
    L.new(src, cv.inputs['Image'])
    hs = N.new('CompositorNodeHueSat')
    hs.name = 'lv2_sat'
    L.new(cv.outputs['Image'], hs.inputs['Image'])
    # paper: a fine tooth and a broad mottle (static: it is the stock, not film grain), then a slight vignette
    last = hs.outputs['Image']
    for nm, scale, depth in (('lv2_tooth', 0.0035, 1), ('lv2_mottle', 0.22, 2)):
        tx = bpy.data.textures.get(nm) or bpy.data.textures.new(nm, 'CLOUDS')
        tx.noise_scale, tx.noise_depth = scale, depth
        tn = N.new('CompositorNodeTexture')
        tn.texture = tx
        mr = N.new('CompositorNodeMapRange')
        mr.name = nm + '_amp'
        mr.inputs[1].default_value, mr.inputs[2].default_value = 0.0, 1.0
        L.new(tn.outputs['Value'], mr.inputs[0])
        mm = N.new('CompositorNodeMixRGB')
        mm.blend_type, mm.name = 'MULTIPLY', nm
        L.new(last, mm.inputs[1]); L.new(mr.outputs[0], mm.inputs[2])
        last = mm.outputs[0]
    el = N.new('CompositorNodeEllipseMask')
    el.width, el.height = 0.92, 0.86
    bl = N.new('CompositorNodeBlur')
    bl.filter_type, bl.use_relative, bl.factor_x, bl.factor_y = 'FAST_GAUSS', True, 22.0, 22.0
    L.new(el.outputs[0], bl.inputs['Image'])
    vr = N.new('CompositorNodeMapRange')
    vr.name = 'lv2_vig_amp'
    vr.inputs[1].default_value, vr.inputs[2].default_value, vr.inputs[4].default_value = 0.0, 1.0, 1.0
    L.new(bl.outputs[0], vr.inputs[0])
    vm = N.new('CompositorNodeMixRGB')
    vm.blend_type, vm.name = 'MULTIPLY', 'lv2_vig'
    L.new(last, vm.inputs[1]); L.new(vr.outputs[0], vm.inputs[2])
    L.new(vm.outputs[0], comp.inputs['Image'])
    _S['comp'] = dict(cv=cv, hs=hs, tooth=N['lv2_tooth'], mottle=N['lv2_mottle'], vig=vm)


def _comp_set(sc, grade, paper):
    c = _S['comp']
    if not c:
        return
    cv = c['cv']
    if grade:
        for ch in range(3):
            cu = cv.mapping.curves[ch]
            pts = _curve_pts(ch)
            while len(cu.points) > 2:
                cu.points.remove(cu.points[1])
            cu.points[0].location, cu.points[1].location = pts[0], pts[-1]
            for x, y in pts[1:-1]:
                cu.points.new(x, y)
        cv.mapping.update()
    cv.inputs['Fac'].default_value = 1.0 if grade else 0.0
    c['hs'].inputs['Saturation'].default_value = _p('grade_sat') if grade else 1.0
    c['hs'].inputs['Fac'].default_value = 1.0 if grade else 0.0
    ct = sc.node_tree
    for nm, key in (('lv2_tooth', 'tooth'), ('lv2_mottle', 'mottle')):
        a = _p(key)
        ct.nodes[nm + '_amp'].inputs[3].default_value, ct.nodes[nm + '_amp'].inputs[4].default_value = 1 - a, 1 + a
        ct.nodes[nm].inputs['Fac'].default_value = 1.0 if paper else 0.0
    ct.nodes['lv2_vig_amp'].inputs[3].default_value = 1 - _p('vignette')
    c['vig'].inputs['Fac'].default_value = 1.0 if paper else 0.0


# ------------------------------------------------------------------------------------------------ the key light
def _key_set(sc, on):
    o = _S['orig']
    sun, amb = _sun(), _amb_node(sc)
    if 'key' not in o:
        o['key'] = dict(sun=(sun.data.angle, tuple(sun.data.color)) if sun else None,
                        amb=tuple(amb.inputs['Color'].default_value) if amb and not amb.inputs['Color'].is_linked else None)
    k = o['key']
    mood = _S['mood']
    if sun and k['sun']:
        ang, col = k['sun']
        if on and mood == 'day':
            h, s, v = colorsys.rgb_to_hsv(*col)
            sun.data.angle = min(ang, math.radians(_p('sun_angle')))
            sun.data.color = colorsys.hsv_to_rgb(h, min(1.0, s * _p('sun_sat')), v)
        else:
            sun.data.angle, sun.data.color = ang, col
    if amb and k['amb']:
        col = k['amb']
        if on and mood in ('day', 'night'):
            h, s, v = colorsys.rgb_to_hsv(*col[:3])
            lum0 = _lum(col)
            c = colorsys.hsv_to_rgb(_p('amb_hue'), max(s, _p('amb_sat')), v)
            f = lum0 / max(1e-5, _lum(c))                       # same luminance: the shadows change colour, not depth
            amb.inputs['Color'].default_value = tuple(x * f for x in c) + (1,)
        else:
            amb.inputs['Color'].default_value = col


# ------------------------------------------------------------------------------------------------ apply
def _setup(sc):
    _S['mood'] = _guess_mood(sc)
    try:
        _S['params'].update(json.loads(os.environ.get('LOOK_V2_PARAMS', '{}')))
    except Exception as e:
        print('LOOK_V2: bad LOOK_V2_PARAMS', e, flush=True)
    _globals()
    _comp_install(sc)
    if not _S['setup']:
        bpy.app.handlers.frame_change_post.append(lambda s, *a: _per_frame(s))
    _S['setup'] = True
    print(f'LOOK_V2 setup: mood {_S["mood"]}', flush=True)


def _per_frame(sc):
    en = _S['enabled'] or set()
    if not _S['setup']:
        return
    if en & {'cardlight', 'rim', 'fgdark', 'levels'}:
        vec, isp, col = _key_light(sc)
        _gset('key_vec', vec)
        _gset('key_is_point', isp)
        f = sc.camera.data.dof.focus_distance if (sc.camera and sc.camera.data.dof.use_dof) else 8.0
        _gset('fg_d0', _p('fg0') * f)
        _gset('fg_d1', _p('fg1') * f)
        if 'rim' in en:
            for _c, m in _cards(sc):
                nd = m.node_tree.nodes
                rt = nd.get('lv2_rim_tex')
                if rt is not None and rt.image != nd['sprite'].image:
                    rt.image = nd['sprite'].image
    if _S['blobs'] or 'contact' in en:
        _blobs_sync(sc, 'contact' in en)


def _apply(sc, enabled):
    """set every switch for this render (idempotent; called before each render)"""
    en = set(enabled)
    _S['enabled'] = en
    if en & CARD_SWITCHES or _S.get('cards_in'):                # (the card nodes cost render time: only when a card switch is on)
        _S['cards_in'] = True
        for _c, m in _cards(sc):                                # (and any card made since the last call)
            _card_install(m)
    mood = _S['mood']
    _key_set(sc, 'key' in en)                                   # first: the card tones follow the ambient colour
    acol, _ast = _ambient(sc)
    mxc = max(max(acol), 1e-4)
    hue = [c / mxc for c in acol]
    ks = _p('shade_sat')
    _gset('shade_tint', [(1 + (h - 1) * ks) * _p('shade_value') for h in hue])
    sun = _sun()
    if _S['params']['thr_a'] is not None:
        a, b = _S['params']['thr_a'], _S['params']['thr_b']
    elif mood == 'day' and sun:
        K = sun.data.energy * _lum(sun.data.color)
        a, b = 0.14 * K, 0.32 * K       # (low: a card edge-on to the sun half-shadows itself in the soft shadow map)
    else:
        a, b = _p('thr_interior') if mood == 'interior' else _p('thr_night')
    _gset('thr_a', a); _gset('thr_b', b)
    _gset('side_lo', _p('side_lo')); _gset('side_hi', _p('side_lo') + 0.3)
    _gset('w_up', _p('w_up')); _gset('hue_amt', _p('hue_amt')); _gset('lit_gain', _p('lit_gain'))
    ink, cream = _lin(_p('ink')), _lin(_p('cream'))
    _gset('lev_scale', [c - i for c, i in zip(cream, ink)]); _gset('lev_off', ink)
    _gset('rim_w', (_p('rim_width') * _p('rim_aspect'), _p('rim_width'), 0.0))
    _gset('rim_col', _p('rim_col')); _gset('rim_mix', _p('rim_mix'))
    _gset('on_light', 1.0 if 'cardlight' in en else 0.0)
    _gset('on_levels', 1.0 if 'levels' in en else 0.0)
    _gset('on_rim', _p('rim_strength') if 'rim' in en else 0.0)
    _gset('on_fg', _p('fg_strength') if 'fgdark' in en else 0.0)
    bm = _blob_material()
    bm.node_tree.nodes['strength'].inputs[1].default_value = _p('contact_strength')
    bm.node_tree.nodes['col'].inputs['Color'].default_value = tuple(_p('contact_col')) + (1,)
    _comp_set(sc, 'grade' in en, 'paper' in en)
    _per_frame(sc)
    bpy.context.view_layer.update()


def _wanted():
    if _S['api_on'] is not None:
        return list(_S['api_on'])
    v = os.environ.get('LOOK_V2', '').strip()
    if not v:
        return []
    out = []
    for s in v.split(','):
        s = s.strip()
        out.extend(ALL_DEFAULT if s == 'all' else [s] if s in SWITCHES else [])
    return out


def enable(switches=('all',), mood=None, **params):
    """opt a scene in from its own code (before its first render)"""
    on = []
    for s in switches:
        on.extend(ALL_DEFAULT if s == 'all' else [s])
    _S['api_on'], _S['api_mood'] = on, mood
    _S['params'].update(params)


def _variants():
    v = os.environ.get('LOOK_V2_AB', '').strip()
    if not v:
        return None
    allv = [('base', None)] + [(s, [s]) for s in SWITCHES] + [('all', list(ALL_DEFAULT))]
    if v in ('1', 'all'):
        return allv
    d = dict(allv)
    out = []
    for nm in v.split(','):
        nm = nm.strip()
        if nm in d:
            out.append((nm, d[nm]))
        elif '+' in nm:                                           # a custom mix: cardlight+levels+grade
            out.append((nm.replace('+', '_'), [s for s in nm.split('+') if s in SWITCHES]))
    return out


def _render(fn, *a, **kw):
    sc = bpy.context.scene
    var = _variants()
    if var is None:
        on = _wanted()
        if not on:
            return fn(*a, **kw)                                 # off: the render is untouched
        if not _S['setup']:
            _setup(sc)
        _apply(sc, on)
        return fn(*a, **kw)
    path0 = sc.render.filepath
    stem, ext = os.path.splitext(path0)
    res = None
    for nm, sw in var:
        sc.render.filepath = f'{stem}__{nm}{ext or ".png"}'
        if sw is None:
            if _S['setup']:
                _apply(sc, [])
        else:
            if not _S['setup']:
                _setup(sc)
            _apply(sc, sw)
        t = time.time()
        res = fn(*a, **kw)
        dt = time.time() - t
        if os.environ.get('LOOK_V2_TIME'):
            t = time.time()
            fn(*a, **kw)
            dt = time.time() - t
        print(f'LOOK_V2 AB {nm}: {dt:.2f} s -> {sc.render.filepath}', flush=True)
    sc.render.filepath = path0
    return res


class _RenderMod:
    def __getattr__(self, k):
        fn = getattr(_real_ops.render, k)
        if k != 'render':
            return fn
        return lambda *a, **kw: _render(fn, *a, **kw)


class _Ops:
    render = _RenderMod()

    def __getattr__(self, k):
        return getattr(_real_ops, k)


if 'look_v2' not in bpy.app.driver_namespace:
    bpy.ops = _Ops()
    bpy.app.driver_namespace['look_v2'] = dict(enable=enable, state=_S, SWITCHES=SWITCHES, ALL_DEFAULT=ALL_DEFAULT)
    print('LOOK_V2 installed:', {k: os.environ.get(k) for k in ('LOOK_V2', 'LOOK_V2_AB', 'LOOK_V2_MOOD')}, flush=True)
